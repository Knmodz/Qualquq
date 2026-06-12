"""Membership gate: require users to join the customer group before using the bot."""

from __future__ import annotations

import logging

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError

from bot.config import Config

logger = logging.getLogger(__name__)

_MEMBER_STATUSES = {"creator", "administrator", "member", "restricted"}

JOIN_PROMPT = (
    "🔒 *Acesso exclusivo para clientes*\n\n"
    "Para usar a loja, entre no nosso grupo de clientes e depois toque em "
    "*Já entrei* para liberar o acesso."
)


async def is_member(bot: Bot, config: Config, user_id: int) -> bool:
    """Return True if the user is in the required group (or if gating is off)."""
    if not config.membership_required:
        return True
    try:
        member = await bot.get_chat_member(config.required_group_chat_id, user_id)
    except TelegramError as exc:
        # If the bot can't read membership (not admin / wrong chat), don't lock users out;
        # log so the operator can fix the configuration.
        logger.warning("Falha ao verificar membership de %s: %s", user_id, exc)
        return True
    return member.status in _MEMBER_STATUSES


def join_keyboard(config: Config) -> InlineKeyboardMarkup:
    rows = []
    if config.required_group_url:
        rows.append([InlineKeyboardButton("➡️ Entrar no grupo", url=config.required_group_url)])
    rows.append([InlineKeyboardButton("✅ Já entrei", callback_data="checkjoin")])
    return InlineKeyboardMarkup(rows)
