"""
/start command handler with welcome image and user registration.
"""
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile
from aiogram.fsm.context import FSMContext
from pathlib import Path

from src.bot.keyboards.main import get_main_menu
from src.database.crud import get_or_create_user
import structlog

logger = structlog.get_logger()
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """
    Handle /start command with welcome image and user registration.
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    # Register or get user from database
    user = await get_or_create_user(user_id, username)
    logger.info("user_started", user_id=user_id, username=username, is_new=user.get("is_new", False))
    
    # Welcome text
    welcome_text = f"""🌙 <b>Добро пожаловать в Lumina Tarot, {username}!</b>

Я — твой проводник в мир древней мудрости Таро. Здесь ты найдешь ответы на вопросы, которые волнуют твою душу.

✨ <b>Что я могу:</b>
• Провести расклады Таро любой сложности
• Дать глубокую интерпретацию карт
• Сохранить историю твоих гаданий
• Помочь понять скрытые знаки судьбы

🔮 <b>Нажми "Открыть Гримуар"</b> чтобы начать свое путешествие в мистический мир карт!

Или выбери один из разделов меню ниже 👇"""
    
    # Try to send welcome image
    welcome_image_path = Path(__file__).parent.parent.parent.parent / "assets" / "welcome.jpg"
    
    try:
        if welcome_image_path.exists():
            await message.answer_photo(
                photo=FSInputFile(welcome_image_path),
                caption=welcome_text,
                parse_mode="HTML",
                reply_markup=get_main_menu()
            )
        else:
            # Fallback to text only if image not found
            await message.answer(
                text=welcome_text,
                parse_mode="HTML",
                reply_markup=get_main_menu()
            )
    except Exception as e:
        logger.error("welcome_image_error", error=str(e))
        await message.answer(
            text=welcome_text,
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
