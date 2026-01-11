"""
Daily reminder scheduler using APScheduler.
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from aiogram import Bot
import structlog

from src.database.crud import get_all_user_ids
from src.config import settings

logger = structlog.get_logger()


async def send_daily_reminder(bot: Bot):
    """
    Send daily reminder to all users at 9:00 AM.
    """
    logger.info("daily_reminder_started")
    
    user_ids = await get_all_user_ids()
    
    reminder_text = """🌅 <b>Доброе утро!</b>

Карта Дня уже ждёт тебя в Гримуаре ✨

Узнай, какая энергия будет сопровождать тебя сегодня и получи совет от карт Таро.

🔮 Открой Гримуар и начни день с мудрости!"""
    
    success_count = 0
    failed_count = 0
    
    for user_id in user_ids:
        try:
            await bot.send_message(
                chat_id=user_id,
                text=reminder_text,
                parse_mode="HTML"
            )
            success_count += 1
        except Exception as e:
            logger.warning("reminder_failed", user_id=user_id, error=str(e))
            failed_count += 1
    
    logger.info("daily_reminder_completed", success=success_count, failed=failed_count)


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    """
    Setup APScheduler with daily reminder job.
    """
    scheduler = AsyncIOScheduler()
    
    # Schedule daily reminder at 9:00 AM Moscow time
    scheduler.add_job(
        send_daily_reminder,
        trigger=CronTrigger(hour=9, minute=0, timezone="Europe/Moscow"),
        args=[bot],
        id="daily_reminder",
        name="Daily Tarot Reminder",
        replace_existing=True
    )
    
    logger.info("scheduler_configured")
    return scheduler
