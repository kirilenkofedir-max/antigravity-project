"""
Message aggregator to debounce rapid user messages.
Combines multiple messages into one LLM call to save API costs.
"""
import asyncio
from collections import defaultdict
from typing import Callable, Awaitable
from src.config import settings
import structlog

logger = structlog.get_logger()

class MessageAggregator:
    def __init__(self):
        self.debounce = settings.DEBOUNCE_TIME
        self.pending: dict[int, list[str]] = defaultdict(list)
        self.timers: dict[int, asyncio.Task] = {}
    
    async def add_message(
        self, 
        user_id: int, 
        text: str, 
        callback: Callable[[int, str], Awaitable[None]]
    ):
        """
        Add a message to the aggregation buffer.
        After debounce period, all pending messages are combined and sent to callback.
        """
        if not settings.USE_MESSAGE_AGGREGATION:
            # Feature flag disabled, process immediately
            await callback(user_id, text)
            return
        
        self.pending[user_id].append(text)
        logger.info("message_aggregated", user_id=user_id, pending_count=len(self.pending[user_id]))
        
        # Cancel existing timer if any
        if user_id in self.timers:
            self.timers[user_id].cancel()
        
        # Start new debounce timer
        async def process_after_debounce():
            await asyncio.sleep(self.debounce)
            messages = self.pending.pop(user_id, [])
            if messages:
                combined = "\n".join(messages)
                logger.info("messages_combined", user_id=user_id, count=len(messages))
                await callback(user_id, combined)
        
        self.timers[user_id] = asyncio.create_task(process_after_debounce())
    
    def cancel_pending(self, user_id: int):
        """Cancel pending aggregation for a user (e.g., on /start command)."""
        if user_id in self.timers:
            self.timers[user_id].cancel()
            self.pending.pop(user_id, None)
            logger.info("aggregation_cancelled", user_id=user_id)

# Global instance
message_aggregator = MessageAggregator()
