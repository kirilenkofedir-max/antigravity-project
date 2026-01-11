"""
Main bot initialization and dispatcher setup.
"""
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
import structlog

from src.config import settings
from src.bot.handlers import start, spreads, profile, help, admin
from src.bot.scheduler import setup_scheduler
from src.database.crud import init_db

logger = structlog.get_logger()


async def setup_bot() -> tuple[Bot, Dispatcher]:
    """
    Initialize bot and dispatcher with all handlers.
    """
    # Initialize database
    await init_db()
    
    # Create bot instance
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN.get_secret_value())
    
    # Create dispatcher with FSM storage
    dp = Dispatcher(storage=MemoryStorage())
    
    # Register routers
    dp.include_router(start.router)
    dp.include_router(spreads.router)
    dp.include_router(profile.router)
    dp.include_router(help.router)
    dp.include_router(admin.router)
    
    # Setup scheduler
    scheduler = setup_scheduler(bot)
    scheduler.start()
    
    logger.info("bot_initialized")
    
    return bot, dp
