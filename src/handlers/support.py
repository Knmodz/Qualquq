from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from src.keyboards import back_button

router = Router()


@router.callback_query(F.data == "suporte")
async def suporte(callback: types.CallbackQuery):
    """Support handler"""
    text = """
<b>☎️ Central de Suporte</b>

<b>Horário de Atendimento:</b>
Seg - Sex: 09:00 - 18:00
Sab: 10:00 - 14:00
Dom: Fechado

<b>Entre em contato conosco:</b>
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="💬 Chat com Suporte",
                url="https://t.me/KUSHHSUPORTE"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📝 Abrir Ticket",
                callback_data="abrir_ticket"
            ),
        ],
        [
            InlineKeyboardButton(
                text="❓ FAQ",
                callback_data="faq"
            ),
        ],
        back_button(),
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "abrir_ticket")
async def abrir_ticket(callback: types.CallbackQuery):
    """Open support ticket"""
    text = """
<b>📝 Abrir Ticket de Suporte</b>

Escolha o assunto do seu problema:
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="👤 Problemas na Conta",
                callback_data="ticket:account"
            ),
        ],
        [
            InlineKeyboardButton(
                text="💳 Problemas com Cartão",
                callback_data="ticket:card"
            ),
        ],
        [
            InlineKeyboardButton(
                text="💰 Problemas de Transação",
                callback_data="ticket:transaction"
            ),
        ],
        [
            InlineKeyboardButton(
                text="❓ Outro",
                callback_data="ticket:other"
            ),
        ],
        back_button(),
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()