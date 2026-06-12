from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu keyboard"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="💳 Comprar CC",
                callback_data="comprar_cc"
            ),
        ],
        [
            InlineKeyboardButton(
                text="💼 Minha Conta",
                callback_data="minha_conta"
            ),
            InlineKeyboardButton(
                text="💵 Adicionar Saldo",
                callback_data="adicionar_saldo"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🔄 Trocas",
                callback_data="trocas"
            ),
            InlineKeyboardButton(
                text="👑 Dono",
                callback_data="dono_info"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🔧 Ferramentas GRÁTIS",
                callback_data="ferramentas"
            ),
        ],
        [
            InlineKeyboardButton(
                text="☎️ Suporte",
                callback_data="suporte"
            ),
        ],
    ])


def back_button() -> list:
    """Back button"""
    return [InlineKeyboardButton(text="🔙 Voltar", callback_data="back_to_menu")]


def cancel_button() -> InlineKeyboardMarkup:
    """Cancel button"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="❌ Cancelar", callback_data="cancel"),
        ],
    ])