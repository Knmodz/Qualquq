"""Admin handlers: inspect orders and manage card stock.

Access is restricted to the Telegram user IDs listed in ADMIN_IDS.
"""

from __future__ import annotations

from datetime import datetime, timezone

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

from bot.config import Config
from bot.money import format_cents
from bot.storage import Store


def _store(context: ContextTypes.DEFAULT_TYPE) -> Store:
    return context.application.bot_data["store"]


def _config(context: ContextTypes.DEFAULT_TYPE) -> Config:
    return context.application.bot_data["config"]


async def _guard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    config = _config(context)
    user = update.effective_user
    if user is None or not config.is_admin(user.id):
        await update.effective_message.reply_text("⛔ Acesso restrito a administradores.")
        return False
    return True


async def orders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _guard(update, context):
        return
    store = _store(context)
    config = _config(context)
    orders = store.list_orders()
    if not orders:
        await update.effective_message.reply_text("Nenhum pedido ainda.")
        return
    lines = ["*Últimos pedidos:*"]
    for o in orders:
        when = datetime.fromtimestamp(o.created_at, tz=timezone.utc).strftime("%d/%m %H:%M")
        lines.append(
            f"`{o.id}` • {o.status} • {format_cents(o.price_cents, config.currency)} • "
            f"{o.product_name} • @{o.username} • {when}"
        )
    await update.effective_message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)


async def stock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _guard(update, context):
        return
    store = _store(context)
    lines = ["*Estoque atual:*"]
    for p in store.list_products():
        lines.append(f"• {p.name} (`{p.id}`): {store.stock_count(p.id)} unid.")
    await update.effective_message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)


async def addstock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _guard(update, context):
        return
    store = _store(context)
    args = context.args or []
    if len(args) < 2:
        await update.effective_message.reply_text(
            "Uso: /addstock <product_id> <codigo1> [codigo2 ...]"
        )
        return
    product_id, codes = args[0], args[1:]
    try:
        total = store.add_stock(product_id, codes)
    except KeyError:
        await update.effective_message.reply_text(f"Produto `{product_id}` não existe.")
        return
    await update.effective_message.reply_text(
        f"Adicionados {len(codes)} código(s). Estoque de `{product_id}`: {total}.",
        parse_mode=ParseMode.MARKDOWN,
    )


async def addbalance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _guard(update, context):
        return
    store = _store(context)
    config = _config(context)
    args = context.args or []
    if len(args) != 2:
        await update.effective_message.reply_text("Uso: /addbalance <user_id> <valor_em_reais>")
        return
    try:
        user_id = int(args[0])
        cents = round(float(args[1].replace(",", ".")) * 100)
    except ValueError:
        await update.effective_message.reply_text("Valores inválidos. Ex.: /addbalance 123456 50")
        return
    wallet = store.add_balance(user_id, cents)
    await update.effective_message.reply_text(
        f"Saldo de `{user_id}`: {format_cents(wallet.balance_cents, config.currency)}.",
        parse_mode=ParseMode.MARKDOWN,
    )


def register(app: Application) -> None:
    app.add_handler(CommandHandler("orders", orders_cmd))
    app.add_handler(CommandHandler("stock", stock_cmd))
    app.add_handler(CommandHandler("addstock", addstock_cmd))
    app.add_handler(CommandHandler("addbalance", addbalance_cmd))
