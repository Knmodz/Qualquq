from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from src.keyboards import back_button

router = Router()

# Card products data
CARD_PRODUCTS = {
    "classic": {
        "name": "CLASSIC",
        "min": 200.0,
        "description": "Cartão pré-pago CLASSIC\nValor inicial: R$200 até R$5.000",
    },
    "gold": {
        "name": "GOLD/PLATINUM",
        "min": 400.0,
        "description": "Cartão pré-pago GOLD/PLATINUM\nValor inicial: R$400 até R$10.000\nBenefícios extras e pontos.",
    },
    "black": {
        "name": "BLACK/INFINITE",
        "min": 1000.0,
        "description": "Cartão pré-pago BLACK/INFINITE\nValor inicial: R$1.000 até R$50.000\n✨ Benefícios Premium",
    },
}


@router.callback_query(F.data == "comprar_cc")
async def comprar_cc(callback: types.CallbackQuery):
    """Show card purchase options"""
    text = "<b>💳 Escolha o tipo de cartão:</b>\n\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🏁 CLASSIC (R$200+)",
                callback_data="select_card:classic"
            )
        ],
        [
            InlineKeyboardButton(
                text="💎 GOLD/PLATINUM (R$400+)",
                callback_data="select_card:gold"
            )
        ],
        [
            InlineKeyboardButton(
                text="👑 BLACK/INFINITE (R$1000+)",
                callback_data="select_card:black"
            )
        ],
        back_button(),
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("select_card:"))
async def select_card(callback: types.CallbackQuery):
    """Handle card selection"""
    card_type = callback.data.split(":")[1]
    card_info = CARD_PRODUCTS.get(card_type)
    
    if not card_info:
        await callback.answer("Cartão não encontrado", show_alert=True)
        return
    
    text = f"""
<b>{card_info['description']}</b>

Valor mínimo: <b>R${card_info['min']:.2f}</b>

Deseja continuar com a compra?
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Confirmar",
                callback_data=f"confirm_purchase:{card_type}"
            ),
            InlineKeyboardButton(
                text="❌ Cancelar",
                callback_data="comprar_cc"
            ),
        ],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()