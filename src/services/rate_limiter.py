"""
Rate limiter service using Redis to prevent API cost overruns.
Limits LLM calls per user, not message input.
"""
import redis.asyncio as redis
from src.config import settings
import structlog

logger = structlog.get_logger()

class RateLimiter:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.limit = settings.LLM_CALLS_PER_MINUTE
    
    async def check_and_increment(self, user_id: int) -> bool:
        """
        Check if user can make an LLM call and increment counter.
        Returns True if allowed, False if rate limited.
        """
        if not settings.USE_RATE_LIMITING:
            return True  # Feature flag disabled
            
        key = f"llm_calls:{user_id}"
        
        try:
            current = await self.redis.get(key)
            
            if current is None:
                # First call in this minute
                await self.redis.setex(key, 60, 1)
                logger.info("rate_limit_first_call", user_id=user_id)
                return True
            
            if int(current) >= self.limit:
                logger.warning("rate_limit_exceeded", user_id=user_id, calls=current)
                return False
            
            # Increment counter
            await self.redis.incr(key)
            logger.info("rate_limit_incremented", user_id=user_id, calls=int(current) + 1)
            return True
            
        except Exception as e:
            logger.error("rate_limit_error", error=str(e))
            return True  # Fail open to not block users on Redis errors
    
    async def get_remaining(self, user_id: int) -> int:
        """Get remaining LLM calls for user in current minute."""
        key = f"llm_calls:{user_id}"
        current = await self.redis.get(key)
        if current is None:
            return self.limit
        return max(0, self.limit - int(current))
    
    async def close(self):
        """Close Redis connection."""
        await self.redis.close()

# Global instance
rate_limiter = RateLimiter()
