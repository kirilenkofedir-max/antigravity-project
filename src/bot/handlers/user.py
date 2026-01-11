import structlog
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo

from src.brain.graph import get_graph
from src.config import settings
from src.services.rate_limiter import rate_limiter
from src.services.message_aggregator import message_aggregator

logger = structlog.get_logger()
router = Router()

# Helper for Dynamic Keyboard
def get_main_menu():
    """Generate keyboard with current WEBAPP_URL."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔮 Открыть Гримуар", web_app=WebAppInfo(url=settings.WEBAPP_URL))],
            [KeyboardButton(text="📖 Карта Дня"), KeyboardButton(text="❓ Помощь")]
        ],
        resize_keyboard=True,
        persistent=True,
        input_field_placeholder="Спроси меня о картах Таро..."
    )

from datetime import datetime

@router.message(CommandStart())
async def cmd_start(message: Message):
    """
    Handle /start command with dynamic persistent menu.
    """
    user_id = message.from_user.id
    now = datetime.now().strftime("%H:%M:%S")
    logger.info("user_started_triggered", user_id=user_id, url=settings.WEBAPP_URL)
    
    # Cancel any pending message aggregation
    message_aggregator.cancel_pending(user_id)
    
    await message.answer(
        f"🔮 **Приветствую, путник.**\n\n"
        "Я — Lumina, твой проводник в мир Таро.\n\n"
        "**Как запустить Гримуар (Мини-приложение):**\n"
        "1. Нажми кнопку «🔮 Открыть Гримуар» ниже.\n"
        "2. Если откроется страница с запросом пароля — введи этот IP-адрес: `145.224.101.99` и нажми кнопку Continue.\n"
        "3. После этого приложение загрузится.\n\n"
        "**Что я еще умею:**\n"
        "• Интерпретировать карты в чате\n"
        "• Давать быстрый совет (📖 Карта Дня)\n\n"
        f"🕒 Соединение обновлено в {now}",
        reply_markup=get_main_menu()
    )

@router.message(Command("help"))
@router.message(F.text == "❓ Помощь")
async def cmd_help(message: Message):
    """Show help message."""
    await message.answer(
        "**Как пользоваться ботом:**\n\n"
        "1️⃣ Просто напиши вопрос о картах (например: \"Что значит Туз Пентаклей?\")\n"
        "2️⃣ Нажми 📖 Карта Дня для быстрого совета\n"
        "3️⃣ Открой 🔮 Гримуар для полноценных раскладов\n\n"
        "Я использую древние знания для интерпретации карт. Спрашивай смело!",
        reply_markup=get_main_menu()
    )

@router.message(F.text == "📖 Карта Дня")
async def card_of_the_day(message: Message):
    """Quick action: draw and interpret one card."""
    user_id = message.from_user.id
    logger.info("card_of_day_requested", user_id=user_id)
    
    # Check rate limit
    if not await rate_limiter.check_and_increment(user_id):
        remaining = await rate_limiter.get_remaining(user_id)
        await message.answer(
            f"⏳ Ты слишком часто обращаешься к картам. "
            f"Подожди немного... (осталось {remaining} запросов в минуту)",
            reply_markup=get_main_menu()
        )
        return
    
    # Simulate card draw
    await message.answer("🃏 Тасую колоду...")
    
    try:
        # Process through LangGraph
        active_graph = await get_graph()
        config = {"configurable": {"thread_id": str(user_id)}}
        
        # Get final response
        result = await active_graph.ainvoke(
            {"messages": [("user", "Вытяни для меня карту дня и дай совет")]},
            config
        )
        
        await message.answer(
            result["messages"][-1].content,
            reply_markup=get_main_menu()
        )
    except Exception as e:
        logger.error("card_of_day_error", error=str(e), user_id=user_id)
        await message.answer(
            "🌙 Видения туманны... Попробуй еще раз чуть позже.",
            reply_markup=get_main_menu()
        )

@router.message(F.text)
async def handle_text_message(message: Message):
    """
    Handle all other text messages with rate limiting and aggregation.
    """
    user_id = message.from_user.id
    text = message.text
    
    logger.info("user_message", user_id=user_id, text=text)
    print(f"DEBUG: Handler received message from {user_id}: {text}")
    
    async def process_message(uid: int, combined_text: str):
        """Callback for message aggregator."""
        print(f"DEBUG: process_message callback triggered for {uid}")
        
        # Check rate limit
        if not await rate_limiter.check_and_increment(uid):
            remaining = await rate_limiter.get_remaining(uid)
            await message.answer(
                f"⏳ Слишком много вопросов сразу. Дай мне минутку... "
                f"(осталось {remaining} запросов)",
                reply_markup=get_main_menu()
            )
            return
        
        try:
            # Send typing indicator
            await message.bot.send_chat_action(chat_id=uid, action="typing")
            
            # Get graph instance
            print(f"DEBUG: Invoking graph for {uid}...")
            active_graph = await get_graph()
            
            # Process through LangGraph
            config = {"configurable": {"thread_id": str(uid)}}
            result = await active_graph.ainvoke(
                {"messages": [("user", combined_text)]},
                config
            )
            print(f"DEBUG: Graph success for {uid}, sending response...")
            
            # Send response
            await message.answer(
                result["messages"][-1].content,
                reply_markup=get_main_menu()
            )
            
        except Exception as e:
            error_msg = str(e)
            logger.error("brain_error", error=error_msg, user_id=uid)
            print(f"DEBUG BRAIN ERROR for {uid}: {error_msg}")
            
            if "429" in error_msg or "Resource" in error_msg:
                user_friendly_err = (
                    "🔮 **Духовное истощение.**\n\n"
                    "Я потратила много энергии на предыдущий ответ. Пожалуйста, подожди минуту, "
                    "прежде чем спрашивать снова (лимит запросов Google исчерпан)."
                )
            else:
                user_friendly_err = "🌙 Извини, произошла ошибка в моих видениях. Попробуй переформулировать вопрос."
                
            await message.answer(
                user_friendly_err,
                reply_markup=get_main_menu()
            )
    
    # Add to aggregator (will process after debounce or immediately if disabled)
    await message_aggregator.add_message(user_id, text, process_message)
