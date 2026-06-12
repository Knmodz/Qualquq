from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()


@router.callback_query(F.data.startswith("confirm_purchase:"))
async def confirm_purchase(callback: types.CallbackQuery):
    """Confirm purchase and show payment methods"""
    card_type = callback.data.split(":")[1]
    
    text = f"""
<b>💳 Confirmar Compra</b>

Tipo: <b>{card_type.upper()}</b>

Escolha o método de pagamento:
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="💳 Cartão de Crédito",
                callback_data=f"pay_method:card:{card_type}"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🔑 PIX",
                callback_data=f"pay_method:pix:{card_type}"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🏦 Transferência Bancária",
                callback_data=f"pay_method:transfer:{card_type}"
            ),
        ],
        [
            InlineKeyboardButton(
                text="❌ Cancelar",
                callback_data="comprar_cc"
            ),
        ],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("pay_method:"))
async def pay_method(callback: types.CallbackQuery):
    """Handle payment method selection"""
    parts = callback.data.split(":")
    method = parts[1]
    card_type = parts[2]
    
    text = f"""
<b>✅ Compra Recebida!</b>

Cartão: <b>{card_type.upper()}</b>
Método: <b>{method.upper()}</b>

⏳ Processando seu pedido...

Você receberá os dados do cartão em breve.

Para mais informações, entre em contato com nosso suporte.
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🔙 Voltar ao Menu",
                callback_data="back_to_menu"
            ),
        ],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer("Pedido processado com sucesso!", show_alert=True)