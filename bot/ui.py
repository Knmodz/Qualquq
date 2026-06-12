"""Reusable text and keyboard builders for the customer flow."""

from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from bot.money import format_cents
from bot.storage import Product, Store

WELCOME = (
    "👋 *Bem-vindo(a) à loja de cartões pré-pagos!*\n\n"
    "Vendemos cartões pré-pagos virtuais emitidos por instituição autorizada.\n"
    "Escolha uma opção abaixo para começar."
)

DISCLAIMER = (
    "_Cartões emitidos por instituição autorizada. Entrega do código é digital e "
    "imediata após a confirmação do pagamento._"
)


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🛒 Ver cartões", callback_data="list")],
            [InlineKeyboardButton("ℹ️ Ajuda", callback_data="help")],
        ]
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


def product_detail_text(product: Product, currency: str, stock: int) -> str:
    status = f"✅ Em estoque ({stock})" if stock > 0 else "❌ Esgotado"
    return (
        f"*{product.name}*\n\n"
        f"{product.description}\n\n"
        f"💳 Valor de face: {format_cents(product.face_value_cents, currency)}\n"
        f"💰 Preço: *{format_cents(product.price_cents, currency)}*\n"
        f"📦 {status}\n\n"
        f"{DISCLAIMER}"
    )


def product_detail_keyboard(product: Product, in_stock: bool) -> InlineKeyboardMarkup:
    rows = []
    if in_stock:
        rows.append(
            [InlineKeyboardButton("🛍️ Comprar", callback_data=f"buy:{product.id}")]
        )
    rows.append([InlineKeyboardButton("⬅️ Voltar aos cartões", callback_data="list")])
    return InlineKeyboardMarkup(rows)


def payment_keyboard(order_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✅ Já paguei", callback_data=f"paid:{order_id}")],
            [InlineKeyboardButton("❌ Cancelar", callback_data=f"cancel:{order_id}")],
        ]
    )
