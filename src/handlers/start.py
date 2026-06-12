from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from src.database import get_user, create_user
from src.keyboards import main_menu_keyboard

router = Router()


@router.message(Command("start"))
async def cmd_start(message: types.Message):
    """Start command handler"""
    user = await get_user(message.from_user.id)
    
    if not user:
        # Create new user
        await create_user(
            telegram_id=message.from_user.id,
            first_name=message.from_user.first_name or "User",
            last_name=message.from_user.last_name or "",
            username=message.from_user.username
        )
    
    welcome_text = f"""
🏆 <b>Bem-vindo ao UrsStore Bot!</b>

Olá {message.from_user.first_name}! 👋

<b>MATERIAL DEBITANDO GARANTIDO SAINDO DO FORNO!!</b> 🔥

<b>GARANTIA DE SALDO PARA BANCOS FÍSICOS!!</b>

📋 <b>Nossos Cartões:</b>
• <b>CLASSIC</b> - R$200+ ✨
• <b>GOLD/PLATINUM</b> - R$400+ 💎
• <b>BLACK/INFINITE</b> - R$1000+ 👑

💳 Selecione uma opção abaixo para começar:
"""
    
    await message.answer(
        welcome_text,
        reply_markup=main_menu_keyboard(),
        parse_mode="HTML"
    )


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Help command"""
    help_text = """
<b>📚 Central de Ajuda</b>

<b>Como usar o bot:</b>
1️⃣ Clique em "Comprar CC" para visualizar nossos cartões
2️⃣ Escolha o tipo que deseja
3️⃣ Faça o pagamento
4️⃣ Receba seu cartão em segundos!

<b>Dúvidas?</b>
Clique em "Suporte" para falar com nossa equipe

<b>Termos:</b>
Todos os cartões são garantidos e emitidos por instituição autorizada.
"""
    
    await message.answer(help_text, parse_mode="HTML", reply_markup=main_menu_keyboard())