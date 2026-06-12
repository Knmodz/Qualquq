"""Customer-facing handlers: storefront panel, wallet and buying a card."""

from __future__ import annotations

import logging
from pathlib import Path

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
from bot.storage import InsufficientBalanceError, OutOfStockError, Store

logger = logging.getLogger(__name__)

HELP_TEXT = (
    "*Como funciona*\n\n"
    "1. Toque em *Adicionar Saldo* e escolha o valor.\n"
    "2. Toque em *Comprar*, escolha o cartão e confirme com seu saldo.\n"
    "3. Você recebe o código do cartão na hora.\n\n"
    "Comandos: /start /help"
)

TROCAS_TEXT = (
    "🔁 *Trocas*\n\n"
    "Use seus pontos para trocar por benefícios. Em breve novas opções por aqui."
)

TOOLS_TEXT = (
    "🛠️ *Ferramentas GRÁTIS*\n\n"
    "Conteúdos e utilidades para clientes. Em breve novidades."
)


def _store(context: ContextTypes.DEFAULT_TYPE) -> Store:
    return context.application.bot_data["store"]


def _config(context: ContextTypes.DEFAULT_TYPE) -> Config:
    return context.application.bot_data["config"]


def _provider(context: ContextTypes.DEFAULT_TYPE) -> PaymentProvider:
    return context.application.bot_data["provider"]


def _display_name(user) -> str:
    return user.username and f"@{user.username}" or user.full_name


def _banner(config: Config):
    """Return a banner source for reply_photo: a local file handle or a URL string."""
    if config.banner_path:
        path = Path(config.banner_path)
        if path.is_file():
            return path.open("rb")
        logger.warning("BANNER_PATH não encontrado: %s", path)
    if config.banner_url:
        return config.banner_url
    return None


async def _edit(query, text: str, markup) -> None:
    """Edit the current message, handling both text and photo (caption) panels."""
    if query.message and query.message.photo:
        await query.edit_message_caption(
            caption=text, parse_mode=ParseMode.MARKDOWN, reply_markup=markup
        )
    else:
        await query.edit_message_text(
            text, parse_mode=ParseMode.MARKDOWN, reply_markup=markup
        )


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


async def _send_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    config = _config(context)
    store = _store(context)
    user = update.effective_user
    wallet = store.get_wallet(user.id)
    text = ui.panel_text(config, _display_name(user), wallet)
    keyboard = ui.panel_keyboard(config)
    banner = _banner(config)
    if banner is not None:
        await update.effective_message.reply_photo(
            photo=banner,
            caption=text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=keyboard,
        )
    else:
        await update.effective_message.reply_text(
            text, parse_mode=ParseMode.MARKDOWN, reply_markup=keyboard
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _ensure_member(update, context):
        return
    await _send_panel(update, context)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(HELP_TEXT, parse_mode=ParseMode.MARKDOWN)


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
    if not await membership.is_member(context.bot, config, query.from_user.id):
        await _edit(query, membership.JOIN_PROMPT, membership.join_keyboard(config))
        return

    if action == "menu":
        await _panel(query, context)
    elif action == "list":
        store = _store(context)
        await _edit(
            query,
            "🛒 *Escolha um cartão*",
            ui.catalog_keyboard(store.list_products(), store),
        )
    elif action == "view":
        await _show_product(query, context, arg)
    elif action == "buy":
        await _buy(query, context, arg)
    elif action == "account":
        await _account(query, context)
    elif action == "addbalance":
        await _edit(
            query,
            "💰 *Adicionar Saldo*\nEscolha um valor:",
            ui.topup_keyboard(config.currency),
        )
    elif action == "topup":
        await _topup(query, context, arg)
    elif action == "trocas":
        await _edit(query, TROCAS_TEXT, ui.back_to_panel_keyboard())
    elif action == "tools":
        await _edit(query, TOOLS_TEXT, ui.back_to_panel_keyboard())
    else:
        logger.warning("Callback desconhecido: %s", data)


async def _panel(query, context) -> None:
    config = _config(context)
    store = _store(context)
    wallet = store.get_wallet(query.from_user.id)
    await _edit(
        query,
        ui.panel_text(config, _display_name(query.from_user), wallet),
        ui.panel_keyboard(config),
    )


async def _account(query, context) -> None:
    config = _config(context)
    store = _store(context)
    wallet = store.get_wallet(query.from_user.id)
    await _edit(
        query,
        ui.account_text(config, _display_name(query.from_user), wallet),
        ui.back_to_panel_keyboard(),
    )


async def _show_product(query, context, product_id: str) -> None:
    store = _store(context)
    config = _config(context)
    product = store.get_product(product_id)
    if product is None:
        await _edit(query, "Cartão não encontrado.", ui.back_to_panel_keyboard())
        return
    wallet = store.get_wallet(query.from_user.id)
    stock = store.stock_count(product_id)
    await _edit(
        query,
        ui.product_detail_text(product, config.currency, stock, wallet.balance_cents),
        ui.product_detail_keyboard(product, stock > 0),
    )


async def _buy(query, context, product_id: str) -> None:
    store = _store(context)
    config = _config(context)
    user = query.from_user
    product = store.get_product(product_id)
    if product is None or store.stock_count(product_id) == 0:
        await _edit(query, "Desculpe, esse cartão está esgotado.", ui.back_to_panel_keyboard())
        return

    try:
        order = store.purchase_with_balance(user.id, _display_name(user), product)
    except InsufficientBalanceError:
        wallet = store.get_wallet(user.id)
        await _edit(
            query,
            "❌ *Saldo insuficiente.*\n\n"
            f"Preço: {format_cents(product.price_cents, config.currency)}\n"
            f"Seu saldo: {format_cents(wallet.balance_cents, config.currency)}\n\n"
            "Adicione saldo para concluir a compra:",
            ui.topup_keyboard(config.currency),
        )
        return
    except OutOfStockError:
        await _edit(query, "Desculpe, esse cartão acabou de esgotar.", ui.back_to_panel_keyboard())
        return

    wallet = store.get_wallet(user.id)
    await _edit(
        query,
        "✅ *Compra concluída!*\n\n"
        f"🛒 {order.product_name}\n"
        f"💳 Código:\n`{order.card_code}`\n\n"
        f"🏦 Saldo: {format_cents(wallet.balance_cents, config.currency)} • 🎟 {wallet.points} pts\n"
        "_Guarde o código com segurança._",
        ui.back_to_panel_keyboard(),
    )


async def _topup(query, context, raw_cents: str) -> None:
    store = _store(context)
    config = _config(context)
    provider = _provider(context)
    user = query.from_user
    try:
        cents = int(raw_cents)
    except ValueError:
        await query.answer("Valor inválido.", show_alert=True)
        return

    charge = provider.create_charge(f"topup-{user.id}-{cents}", cents)
    # Mock provider approves instantly. A real Pix provider would wait for a webhook.
    if not provider.is_paid(charge.charge_id):
        await query.answer("Pagamento ainda não identificado.", show_alert=True)
        return

    wallet = store.add_balance(user.id, cents)
    await _edit(
        query,
        "✅ *Saldo adicionado!*\n\n"
        f"+ {format_cents(cents, config.currency)}\n"
        f"🏦 Novo saldo: *{format_cents(wallet.balance_cents, config.currency)}*\n\n"
        "_(Pagamento simulado; Pix real na próxima etapa.)_",
        ui.back_to_panel_keyboard(),
    )


async def _check_join(query, context) -> None:
    config = _config(context)
    if await membership.is_member(context.bot, config, query.from_user.id):
        await _panel(query, context)
    else:
        await query.answer(
            "Ainda não identificamos você no grupo. Entre e tente novamente.",
            show_alert=True,
        )


def register(app: Application) -> None:
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(
        CallbackQueryHandler(
            on_callback,
            pattern=(
                r"^(checkjoin|menu|list|view|buy|account|addbalance|topup|trocas|tools)(:.*)?$"
            ),
        )
    )
