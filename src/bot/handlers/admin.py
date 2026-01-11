"""
Admin handlers for broadcast and management.
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from src.config import settings
from src.database.crud import get_all_user_ids
import structlog

logger = structlog.get_logger()
router = Router()

# Admin user IDs (add your admin IDs here)
ADMIN_IDS = [123456789]  # Replace with actual admin IDs


class BroadcastStates(StatesGroup):
    waiting_for_message = State()


def is_admin(user_id: int) -> bool:
    """Check if user is admin."""
    return user_id in ADMIN_IDS


@router.message(Command("broadcast"))
async def start_broadcast(message: Message, state: FSMContext):
    """
    Start broadcast process (admin only).
    """
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав для выполнения этой команды.")
        return
    
    await message.answer(
        "📢 <b>Режим рассылки</b>\n\n"
        "Отправьте сообщение (текст, фото, видео), которое нужно разослать всем пользователям.\n"
        "Для отмены используйте /cancel",
        parse_mode="HTML"
    )
    await state.set_state(BroadcastStates.waiting_for_message)
    logger.info("broadcast_started", admin_id=message.from_user.id)


@router.message(BroadcastStates.waiting_for_message)
async def process_broadcast(message: Message, state: FSMContext):
    """
    Process and send broadcast message to all users.
    """
    if message.text and message.text.startswith("/cancel"):
        await state.clear()
        await message.answer("❌ Рассылка отменена.")
        return
    
    # Get all user IDs
    user_ids = await get_all_user_ids()
    
    if not user_ids:
        await message.answer("❌ Нет пользователей для рассылки.")
        await state.clear()
        return
    
    # Send confirmation
    await message.answer(
        f"📊 Начинаю рассылку для {len(user_ids)} пользователей...",
        parse_mode="HTML"
    )
    
    # Broadcast logic
    success_count = 0
    failed_count = 0
    
    for user_id in user_ids:
        try:
            # Forward or copy message based on type
            if message.photo:
                await message.bot.send_photo(
                    chat_id=user_id,
                    photo=message.photo[-1].file_id,
                    caption=message.caption,
                    parse_mode=message.parse_mode
                )
            elif message.video:
                await message.bot.send_video(
                    chat_id=user_id,
                    video=message.video.file_id,
                    caption=message.caption,
                    parse_mode=message.parse_mode
                )
            elif message.text:
                await message.bot.send_message(
                    chat_id=user_id,
                    text=message.text,
                    parse_mode=message.parse_mode
                )
            else:
                await message.copy_to(chat_id=user_id)
            
            success_count += 1
        except Exception as e:
            logger.warning("broadcast_failed_for_user", user_id=user_id, error=str(e))
            failed_count += 1
    
    # Report results
    await message.answer(
        f"✅ <b>Рассылка завершена</b>\n\n"
        f"Успешно: {success_count}\n"
        f"Ошибок: {failed_count}",
        parse_mode="HTML"
    )
    
    await state.clear()
    logger.info("broadcast_completed", success=success_count, failed=failed_count)


@router.message(Command("stats"))
async def show_stats(message: Message):
    """
    Show bot statistics (admin only).
    """
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав для выполнения этой команды.")
        return
    
    user_ids = await get_all_user_ids()
    
    stats_text = f"""📊 <b>Статистика бота</b>

👥 Всего пользователей: {len(user_ids)}
🔮 Активных сегодня: N/A
📈 Новых за неделю: N/A

<i>Расширенная статистика в разработке...</i>"""
    
    await message.answer(stats_text, parse_mode="HTML")
