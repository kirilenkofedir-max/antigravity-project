"""
Help handler with support options.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from src.bot.keyboards.main import get_help_menu
import structlog

logger = structlog.get_logger()
router = Router()


@router.message(F.text == "❔ Помощь")
async def show_help(message: Message):
    """
    Show help menu with support options.
    """
    help_text = """❔ <b>Помощь и Поддержка</b>

Выбери нужный раздел:"""
    
    await message.answer(
        text=help_text,
        parse_mode="HTML",
        reply_markup=get_help_menu()
    )
    logger.info("help_menu_shown", user_id=message.from_user.id)


@router.callback_query(F.data == "help_consultation")
async def consultation_info(callback: CallbackQuery):
    """
    Show consultation booking information.
    """
    consultation_text = """💼 <b>Персональная Консультация</b>

Хочешь получить глубокий личный разбор ситуации от опытного таролога?

<b>Что входит:</b>
🔮 Индивидуальный расклад под твой запрос
📝 Подробная расшифровка каждой карты
💬 Ответы на уточняющие вопросы
📊 Рекомендации и план действий

<b>Формат:</b> Переписка в Telegram
<b>Время:</b> 1-2 часа
<b>Стоимость:</b> от 1500₽

📱 <b>Для записи:</b> @lumina_manager
Менеджер ответит в течение часа и подберет удобное время."""
    
    await callback.message.answer(
        text=consultation_text,
        parse_mode="HTML"
    )
    await callback.answer()
    logger.info("consultation_info_shown", user_id=callback.from_user.id)
