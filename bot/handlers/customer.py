"""Customer-facing handlers: browsing the catalog and buying a card."""

from __future__ import annotations

import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

from bot import membership, ui
from bot.config import Config
from bot.money import format_cents
from bot.payments import PaymentProvider
from bot.storage import OutOfStockError, Store

logger = logging.getLogger(__name__)

HELP_TEXT = (
    "*Como funciona*\n\n"
    "1. Toque em *Ver cartões* e escolha o valor.\n"
    "2. Toque em *Comprar* para gerar o pagamento.\n"
    "3. Após pagar, toque em *Já paguei* para receber o código do cartão.\n\n"
    "Comandos: /start /cards /help"
)


def _store(context: ContextTypes.DEFAULT_TYPE) -> Store:
    return context.application.bot_data["store"]


def _config(context: ContextTypes.DEFAULT_TYPE) -> Config:
    return context.application.bot_data["config"]


def _provider(context: ContextTypes.DEFAULT_TYPE) -> PaymentProvider:
    return context.application.bot_data["provider"]


async def _ensure_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Gate access behind the customer group. Returns True if the user may proceed."""
    config = _config(context)
    user = update.effective_user
    if user is None:
        return False
    if await membership.is_member(context.bot, config, user.id):
        return True
    await update.effective_message.reply_text(
        membership.JOIN_PROMPT,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=membership.join_keyboard(config),
    )
    return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _ensure_member(update, context):
        return
    await update.effective_message.reply_text(
        ui.WELCOME,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ui.main_menu_keyboard(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(HELP_TEXT, parse_mode=ParseMode.MARKDOWN)


async def cards_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _ensure_member(update, context):
        return
    store = _store(context)
    await update.effective_message.reply_text(
        "Escolha um cartão:",
        reply_markup=ui.catalog_keyboard(store.list_products(), store),
    )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    action, _, arg = data.partition(":")

    if action == "checkjoin":
        await _check_join(query, context)
        return

    # Every other interaction requires group membership.
    config = _config(context)
    user = query.from_user
    if not await membership.is_member(context.bot, config, user.id):
        await query.edit_message_text(
            membership.JOIN_PROMPT,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=membership.join_keyboard(config),
        )
        return

    if action == "menu":
        await query.edit_message_text(
            ui.WELCOME, parse_mode=ParseMode.MARKDOWN, reply_markup=ui.main_menu_keyboard()
        )
    elif action == "help":
        await query.edit_message_text(
            HELP_TEXT, parse_mode=ParseMode.MARKDOWN, reply_markup=ui.main_menu_keyboard()
        )
    elif action == "list":
        store = _store(context)
        await query.edit_message_text(
            "Escolha um cartão:",
            reply_markup=ui.catalog_keyboard(store.list_products(), store),
        )
    elif action == "view":
        await _show_product(query, context, arg)
    elif action == "buy":
        await _start_purchase(query, context, arg)
    elif action == "paid":
        await _confirm_payment(query, context, arg)
    elif action == "cancel":
        await _cancel(query, context, arg)
    else:
        logger.warning("Callback desconhecido: %s", data)


async def _show_product(query, context, product_id: str) -> None:
    store = _store(context)
    config = _config(context)
    product = store.get_product(product_id)
    if product is None:
        await query.edit_message_text("Cartão não encontrado.")
        return
    stock = store.stock_count(product_id)
    await query.edit_message_text(
        ui.product_detail_text(product, config.currency, stock),
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ui.product_detail_keyboard(product, stock > 0),
    )


async def _start_purchase(query, context, product_id: str) -> None:
    store = _store(context)
    config = _config(context)
    provider = _provider(context)
    product = store.get_product(product_id)
    if product is None or store.stock_count(product_id) == 0:
        await query.edit_message_text("Desculpe, esse cartão está esgotado.")
        return

    user = query.from_user
    order = store.create_order(user.id, user.username or user.full_name, product)
    charge = provider.create_charge(order.id, product.price_cents)

    text = (
        f"🧾 *Pedido `{order.id}`*\n"
        f"{product.name}\n"
        f"Total: *{format_cents(product.price_cents, config.currency)}*\n\n"
        f"{charge.payload}"
    )
    await query.edit_message_text(
        text, parse_mode=ParseMode.MARKDOWN, reply_markup=ui.payment_keyboard(order.id)
    )


async def _confirm_payment(query, context, order_id: str) -> None:
    store = _store(context)
    provider = _provider(context)
    order = store.get_order(order_id)
    if order is None:
        await query.edit_message_text("Pedido não encontrado.")
        return
    if order.status in ("delivered", "paid"):
        await query.edit_message_text(
            f"✅ Pedido `{order.id}` já entregue.\n\nCódigo do cartão:\n`{order.card_code}`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    if not provider.is_paid(f"mock-{order_id}"):
        await query.answer("Pagamento ainda não identificado.", show_alert=True)
        return

    try:
        order = store.mark_paid_and_fulfill(order_id)
    except OutOfStockError:
        store.cancel_order(order_id)
        await query.edit_message_text(
            "😔 O estoque acabou antes da confirmação. O pedido foi cancelado e nenhum "
            "valor será cobrado. Entre em contato para reembolso, se aplicável."
        )
        return

    await query.edit_message_text(
        "🎉 *Pagamento confirmado!*\n\n"
        f"Pedido `{order.id}`\n"
        f"{order.product_name}\n\n"
        f"💳 Código do seu cartão:\n`{order.card_code}`\n\n"
        "_Guarde este código com segurança._",
        parse_mode=ParseMode.MARKDOWN,
    )


async def _cancel(query, context, order_id: str) -> None:
    store = _store(context)
    store.cancel_order(order_id)
    await query.edit_message_text(
        "Pedido cancelado.", reply_markup=ui.main_menu_keyboard()
    )


async def _check_join(query, context) -> None:
    config = _config(context)
    if await membership.is_member(context.bot, config, query.from_user.id):
        await query.edit_message_text(
            ui.WELCOME, parse_mode=ParseMode.MARKDOWN, reply_markup=ui.main_menu_keyboard()
        )
    else:
        await query.answer(
            "Ainda não identificamos você no grupo. Entre e tente novamente.",
            show_alert=True,
        )


def register(app: Application) -> None:
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("cards", cards_cmd))
    app.add_handler(
        CallbackQueryHandler(
            on_callback,
            pattern=r"^(checkjoin|menu|help|list|view|buy|paid|cancel)(:.*)?$",
        )
    )
