from aiogram import Router, F, types
from aiogram.filters import Command
from src.config import settings

router = Router()


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in settings.admin_ids


@router.message(Command("admin"))
async def admin_panel(message: types.Message):
    """Admin panel"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Acesso negado. Você não é administrador.")
        return
    
    text = """
<b>🔧 Painel Administrativo</b>

<b>Estatísticas:</b>
• Usuários totais: [stats]
• Cartões emitidos: [stats]
• Receita total: R$ [stats]

<b>Comandos:</b>
/users - Listar usuários
/stats - Ver estatísticas
/broadcast - Enviar mensagem em massa
/blockuser - Bloquear usuário
"""
    
    await message.answer(text, parse_mode="HTML")