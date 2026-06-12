"""Reusable text and keyboard builders for the customer flow."""

from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from bot.config import Config
from bot.money import format_cents
from bot.storage import Product, Store, Wallet

DISCLAIMER = (
    "_Cartões emitidos por instituição autorizada. Entrega do código é digital e "
    "imediata após a confirmação do pagamento._"
)

# Preset top-up amounts (in cents) shown on "Adicionar Saldo".
TOPUP_OPTIONS = [5000, 10000, 20000, 50000]


def panel_text(config: Config, user_name: str, wallet: Wallet) -> str:
    """Main storefront panel in the style of the reference UI."""
    lines = [f"🛒 *{config.store_name}* 🔥", ""]
    if config.support_handle:
        lines.append(f"🆘 SUPORTE: {config.support_handle}")
        lines.append("")
    lines += [
        "🏦 *Carteira:*",
        f"├ 🆔 ID: `{wallet.user_id}`",
        f"├ 💰 Saldo: *{format_cents(wallet.balance_cents, config.currency)}*",
        f"├ 🎟️ Pontos: {wallet.points}",
        f"└ 🏷️ Cargo: {wallet.role}",
    ]
    if config.promo_text:
        lines += ["", f"🟢 Promoções: {config.promo_text}"]
    return "\n".join(lines)


def panel_keyboard(config: Config) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton("🛍️ Comprar", callback_data="list")],
        [
            InlineKeyboardButton("👤 Minha Conta", callback_data="account"),
            InlineKeyboardButton("💰 Adicionar Saldo", callback_data="addbalance"),
        ],
        [
            InlineKeyboardButton("🔁 Trocas", callback_data="trocas"),
            InlineKeyboardButton("🛠️ Ferramentas GRÁTIS", callback_data="tools"),
        ],
    ]
    owner_row = []
    if config.owner_handle:
        owner_row.append(
            InlineKeyboardButton("👑 Dono", url=_handle_to_url(config.owner_handle))
        )
    if config.support_handle:
        owner_row.append(
            InlineKeyboardButton("🆘 Suporte", url=_handle_to_url(config.support_handle))
        )
    if owner_row:
        rows.append(owner_row)
    return InlineKeyboardMarkup(rows)


def _handle_to_url(handle: str) -> str:
    if handle.startswith("http"):
        return handle
    return f"https://t.me/{handle.lstrip('@')}"


def back_to_panel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Voltar ao menu", callback_data="menu")]]
    )


def catalog_keyboard(products: list[Product], store: Store) -> InlineKeyboardMarkup:
    rows = []
    for p in products:
        in_stock = store.stock_count(p.id) > 0
        label = f"{p.name} — {format_cents(p.price_cents)}"
        if not in_stock:
            label += " (esgotado)"
        rows.append([InlineKeyboardButton(label, callback_data=f"view:{p.id}")])
    rows.append([InlineKeyboardButton("⬅️ Voltar", callback_data="menu")])
    return InlineKeyboardMarkup(rows)


def product_detail_text(product: Product, currency: str, stock: int, balance_cents: int) -> str:
    status = f"✅ Em estoque ({stock})" if stock > 0 else "❌ Esgotado"
    return (
        f"*{product.name}*\n\n"
        f"{product.description}\n\n"
        f"💳 Valor de face: {format_cents(product.face_value_cents, currency)}\n"
        f"💰 Preço: *{format_cents(product.price_cents, currency)}*\n"
        f"🏦 Seu saldo: {format_cents(balance_cents, currency)}\n"
        f"📦 {status}\n\n"
        f"{DISCLAIMER}"
    )


def product_detail_keyboard(product: Product, in_stock: bool) -> InlineKeyboardMarkup:
    rows = []
    if in_stock:
        rows.append(
            [InlineKeyboardButton("🛍️ Comprar com saldo", callback_data=f"buy:{product.id}")]
        )
    rows.append([InlineKeyboardButton("⬅️ Voltar aos cartões", callback_data="list")])
    return InlineKeyboardMarkup(rows)


def account_text(config: Config, user_name: str, wallet: Wallet) -> str:
    return (
        "👤 *Minha Conta*\n\n"
        f"Nome: {user_name}\n"
        f"🆔 ID: `{wallet.user_id}`\n"
        f"💰 Saldo: *{format_cents(wallet.balance_cents, config.currency)}*\n"
        f"🎟️ Pontos: {wallet.points}\n"
        f"🏷️ Cargo: {wallet.role}"
    )


def topup_keyboard(currency: str) -> InlineKeyboardMarkup:
    rows = []
    for cents in TOPUP_OPTIONS:
        rows.append(
            [
                InlineKeyboardButton(
                    f"➕ {format_cents(cents, currency)}", callback_data=f"topup:{cents}"
                )
            ]
        )
    rows.append([InlineKeyboardButton("⬅️ Voltar ao menu", callback_data="menu")])
    return InlineKeyboardMarkup(rows)
