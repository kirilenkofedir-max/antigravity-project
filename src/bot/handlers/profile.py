"""
Profile handler with database integration.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from src.bot.keyboards.main import get_profile_menu
from src.database.crud import get_user_profile
import structlog

logger = structlog.get_logger()
router = Router()


@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message):
    """
    Show user profile with stats from database.
    """
    user_id = message.from_user.id
    
    # Get profile data from database
    profile = await get_user_profile(user_id)
    
    if not profile:
        await message.answer("❌ Профиль не найден. Используйте /start для регистрации.")
        return
    
    # Format profile text
    status_emoji = "⭐" if profile.get("is_premium") else "🆓"
    status_text = "Premium" if profile.get("is_premium") else "Free"
    
    readings_count = profile.get("readings_count", 0)
    readings_limit = profile.get("readings_limit", 10) if not profile.get("is_premium") else "∞"
    
    profile_text = f"""👤 <b>Твой Профиль</b>

🆔 <b>ID:</b> <code>{user_id}</code>
{status_emoji} <b>Статус:</b> {status_text}
📊 <b>Гаданий выполнено:</b> {readings_count}
🎯 <b>Лимит:</b> {readings_limit}

{'✨ У тебя безлимитный доступ ко всем раскладам!' if profile.get("is_premium") else f'💡 Осталось бесплатных гаданий: {max(0, readings_limit - readings_count)}'}
"""
    
    await message.answer(
        text=profile_text,
        parse_mode="HTML",
        reply_markup=get_profile_menu()
    )
    logger.info("profile_shown", user_id=user_id, is_premium=profile.get("is_premium"))


@router.callback_query(F.data == "buy_premium")
async def buy_premium(callback: CallbackQuery):
    """
    Handle premium purchase request.
    """
    premium_text = """⭐ <b>Premium подписка</b>

<b>Что входит:</b>
✅ Безлимитные расклады
✅ Приоритетная обработка
✅ Расширенные интерпретации
✅ Эксклюзивные расклады
✅ Персональный дневник гаданий

💰 <b>Стоимость:</b> 299₽/месяц

📱 Для оформления напишите @lumina_manager"""
    
    await callback.message.answer(
        text=premium_text,
        parse_mode="HTML"
    )
    await callback.answer()
    logger.info("premium_info_shown", user_id=callback.from_user.id)
