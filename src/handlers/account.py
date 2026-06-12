from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from src.database import get_user
from src.keyboards import back_button

router = Router()


@router.callback_query(F.data == "minha_conta")
async def minha_conta(callback: types.CallbackQuery):
    """Show user account info"""
    user = await get_user(callback.from_user.id)
    
    if not user:
        await callback.answer("Usuário não encontrado", show_alert=True)
        return
    
    text = f"""
<b>👤 Minha Conta</b>

<b>👤 Nome:</b> {user.first_name}
<b>☎️ Telegram ID:</b> {user.telegram_id}
<b>📊 Status:</b> {user.status}

<b>💰 Informações Financeiras:</b>
<b>Saldo:</b> R$ {user.balance:.2f}
<b>Pontos:</b> {user.points:.0f}
<b>👤 Cargo:</b> Usuário

<b>🎁 Promoções Ativas:</b>
✅ <u>CLIQUE AQUI PARA VER PROMOÇÕES</u>
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="💳 Minha Conta",
                callback_data="account_details"
            ),
        ],
        [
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
        ],
        [
            InlineKeyboardButton(
                text="👑 Dono",
                callback_data="dono_info"
            ),
        ],
        back_button(),
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "adicionar_saldo")
async def adicionar_saldo(callback: types.CallbackQuery):
    """Add balance to account"""
    text = """
<b>💰 Adicionar Saldo</b>

Escolha o valor que deseja adicionar:
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="R$50", callback_data="add_balance:50"),
            InlineKeyboardButton(text="R$100", callback_data="add_balance:100"),
        ],
        [
            InlineKeyboardButton(text="R$250", callback_data="add_balance:250"),
            InlineKeyboardButton(text="R$500", callback_data="add_balance:500"),
        ],
        [
            InlineKeyboardButton(text="Outro valor", callback_data="add_balance:custom"),
        ],
        back_button(),
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()