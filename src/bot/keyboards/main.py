"""
Main keyboard layouts for Lumina Tarot Bot.
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from src.config import settings


def get_main_menu() -> ReplyKeyboardMarkup:
    """
    Main reply keyboard with 4 buttons.
    """
    webapp_button = KeyboardButton(
        text="🔮 Открыть Гримуар",
        web_app=WebAppInfo(url=settings.WEBAPP_URL)
    )
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [webapp_button],
            [KeyboardButton(text="📚 О Раскладах"), KeyboardButton(text="👤 Профиль")],
            [KeyboardButton(text="❔ Помощь")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )
    return keyboard


def get_spreads_menu() -> InlineKeyboardMarkup:
    """
    Inline keyboard for spreads overview.
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌅 Карта Дня", callback_data="spread_daily")],
        [InlineKeyboardButton(text="🔮 Триплет", callback_data="spread_three")],
        [InlineKeyboardButton(text="❤️ Отношения", callback_data="spread_love")],
        [InlineKeyboardButton(text="✝️ Кельтский Крест", callback_data="spread_celtic")]
    ])
    return keyboard


def get_spread_detail(spread_type: str) -> InlineKeyboardMarkup:
    """
    Inline keyboard for specific spread detail with 'Try' button.
    """
    deep_link = f"{settings.WEBAPP_URL}?spread={spread_type}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Попробовать", web_app=WebAppInfo(url=deep_link))],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="spreads_back")]
    ])
    return keyboard


def get_help_menu() -> InlineKeyboardMarkup:
    """
    Inline keyboard for help section.
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Канал сообщества", url="https://t.me/lumina_tarot")],
        [InlineKeyboardButton(text="💼 Заказать консультацию", callback_data="help_consultation")],
        [InlineKeyboardButton(text="🆘 Поддержка", url="https://t.me/lumina_support")]
    ])
    return keyboard


def get_profile_menu() -> InlineKeyboardMarkup:
    """
    Inline keyboard for profile section.
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Купить Premium", callback_data="buy_premium")]
    ])
    return keyboard
