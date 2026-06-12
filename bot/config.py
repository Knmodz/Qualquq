"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: frozenset[int]
    payment_provider: str
    currency: str
    # Customer group/channel the user must join before using the bot.
    # Accepts "@username" (public) or a numeric chat id (private; bot must be admin).
    required_group_chat: str
    required_group_url: str
    # Storefront cosmetics (panel in the style of the reference UI).
    store_name: str
    support_handle: str
    owner_handle: str
    promo_text: str
    banner_url: str
    banner_path: str
    catalog_path: Path = field(default=DATA_DIR / "catalog.json")
    orders_path: Path = field(default=DATA_DIR / "orders.json")
    wallets_path: Path = field(default=DATA_DIR / "wallets.json")

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_ids

    @property
    def membership_required(self) -> bool:
        return bool(self.required_group_chat)

    @property
    def required_group_chat_id(self) -> str | int:
        """Chat identifier accepted by Bot.get_chat_member."""
        chat = self.required_group_chat
        if chat.lstrip("-").isdigit():
            return int(chat)
        return chat


def _parse_admin_ids(raw: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ids.add(int(part))
        except ValueError:
            raise ValueError(f"ADMIN_IDS contém um valor inválido: {part!r}") from None
    return frozenset(ids)


def load_config() -> Config:
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "BOT_TOKEN não definido. Copie .env.example para .env e preencha o token do @BotFather."
        )
    return Config(
        bot_token=token,
        admin_ids=_parse_admin_ids(os.environ.get("ADMIN_IDS", "")),
        payment_provider=os.environ.get("PAYMENT_PROVIDER", "mock").strip().lower(),
        currency=os.environ.get("CURRENCY", "BRL").strip().upper(),
        required_group_chat=os.environ.get("REQUIRED_GROUP_CHAT", "").strip(),
        required_group_url=os.environ.get("REQUIRED_GROUP_URL", "").strip(),
        store_name=os.environ.get("STORE_NAME", "URSO STORE").strip(),
        support_handle=os.environ.get("SUPPORT_HANDLE", "").strip(),
        owner_handle=os.environ.get("OWNER_HANDLE", "").strip(),
        promo_text=os.environ.get("PROMO_TEXT", "").strip(),
        banner_url=os.environ.get("BANNER_URL", "").strip(),
        banner_path=os.environ.get("BANNER_PATH", "").strip(),
    )
