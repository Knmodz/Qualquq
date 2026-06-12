"""Entry point: wires config, storage, payments and handlers, then polls Telegram."""

from __future__ import annotations

import logging

from telegram import BotCommand
from telegram.ext import Application, ContextTypes

from bot.config import load_config
from bot.handlers import admin, customer
from bot.payments import get_provider
from bot.storage import Store

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def _post_init(app: Application) -> None:
    await app.bot.set_my_commands(
        [
            BotCommand("start", "Iniciar e ver o menu"),
            BotCommand("cards", "Listar cartões disponíveis"),
            BotCommand("help", "Como comprar"),
        ]
    )


async def _on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Erro ao processar update", exc_info=context.error)


def build_application() -> Application:
    config = load_config()
    store = Store(config.catalog_path, config.orders_path, config.wallets_path)
    provider = get_provider(config.payment_provider)

    app = Application.builder().token(config.bot_token).post_init(_post_init).build()
    app.bot_data["config"] = config
    app.bot_data["store"] = store
    app.bot_data["provider"] = provider

    customer.register(app)
    admin.register(app)
    app.add_error_handler(_on_error)
    return app


def main() -> None:
    app = build_application()
    logger.info("Bot iniciado. Aguardando mensagens...")
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
