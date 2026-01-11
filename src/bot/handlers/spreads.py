"""
Spreads information handler with inline navigation.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.bot.keyboards.main import get_spreads_menu, get_spread_detail
import structlog

logger = structlog.get_logger()
router = Router()


# Spread descriptions
SPREADS_INFO = {
    "daily": {
        "title": "🌅 Карта Дня",
        "description": """<b>Карта Дня</b> — это твой личный компас на сегодня.

Одна карта раскроет:
• Энергию дня и её влияние на тебя
• Совет, как использовать эту энергию
• На что обратить особое внимание

⏱ <i>Время расклада: 1-2 минуты</i>"""
    },
    "three": {
        "title": "🔮 Триплет (Три Карты)",
        "description": """<b>Расклад на Три Карты</b> — классика Таро.

Три карты покажут:
📍 <b>Прошлое</b> — что привело к текущей ситуации
📍 <b>Настоящее</b> — твоё положение сейчас
📍 <b>Будущее</b> — куда ведёт твой путь

⏱ <i>Время расклада: 3-5 минут</i>"""
    },
    "love": {
        "title": "❤️ Расклад на Отношения",
        "description": """<b>Расклад на Отношения</b> — зеркало чувств.

Карты раскроют:
💭 Мысли партнёра
💖 Его истинные чувства
🔮 Потенциал ваших отношений
⚠️ Скрытые препятствия

⏱ <i>Время расклада: 5-7 минут</i>"""
    },
    "celtic": {
        "title": "✝️ Кельтский Крест",
        "description": """<b>Кельтский Крест</b> — самый глубокий расклад.

10 карт раскроют:
🎯 Суть ситуации и влияющие факторы
🌊 Прошлое, настоящее, будущее
👤 Твои мысли и чувства окружающих
🏔 Надежды, страхи и итоговый результат

⏱ <i>Время расклада: 10-15 минут</i>"""
    }
}


@router.message(F.text == "📚 О Раскладах")
async def spreads_overview(message: Message):
    """
    Show spreads overview with inline buttons.
    """
    text = """📚 <b>Доступные Расклады Таро</b>

Выбери расклад, чтобы узнать подробности:"""
    
    await message.answer(
        text=text,
        parse_mode="HTML",
        reply_markup=get_spreads_menu()
    )
    logger.info("spreads_menu_shown", user_id=message.from_user.id)


@router.callback_query(F.data.startswith("spread_"))
async def spread_detail(callback: CallbackQuery):
    """
    Show specific spread details.
    """
    spread_type = callback.data.replace("spread_", "")
    
    if spread_type not in SPREADS_INFO:
        await callback.answer("Расклад не найден", show_alert=True)
        return
    
    info = SPREADS_INFO[spread_type]
    
    await callback.message.edit_text(
        text=info["description"],
        parse_mode="HTML",
        reply_markup=get_spread_detail(spread_type)
    )
    await callback.answer()
    logger.info("spread_detail_shown", user_id=callback.from_user.id, spread=spread_type)


@router.callback_query(F.data == "spreads_back")
async def spreads_back(callback: CallbackQuery):
    """
    Return to spreads overview.
    """
    text = """📚 <b>Доступные Расклады Таро</b>

Выбери расклад, чтобы узнать подробности:"""
    
    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=get_spreads_menu()
    )
    await callback.answer()
