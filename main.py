import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage
from src.config import settings
from src.handlers import routers
from src.database import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=settings.bot_token)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Include routers
for router in routers:
    dp.include_router(router)


async def on_startup():
    """Startup handler"""
    await init_db()
    logger.info(f"✅ Bot started: {settings.bot_username}")


async def on_shutdown():
    """Shutdown handler"""
    await bot.session.close()
    logger.info("❌ Bot stopped")


async def main():
    """Main function"""
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    await on_startup()
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())