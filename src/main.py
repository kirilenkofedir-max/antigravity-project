import asyncio
import structlog
import uvicorn
from src.config import settings
from src.bot.bot import setup_bot
from src.web.app import socket_app

# Setup logging
structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ]
)
logger = structlog.get_logger()

async def start_bot_polling(bot, dp):
    """Run Aiogram Polling"""
    try:
        logger.info("bot_polling_started")
        print(">>> Telegram Bot Polling IS ACTIVE")
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error("bot_polling_failed", error=str(e))
        print(f"!!! Bot Polling CRASHED: {e}")
        raise

async def start_web():
    """Run FastAPI + SocketIO Uvicorn"""
    try:
        logger.info("web_server_started")
        print(">>> Web Server (SocketIO) IS ACTIVE")
        config = uvicorn.Config(
            socket_app,
            host="0.0.0.0",
            port=8000,
            log_level="warning"
        )
        server = uvicorn.Server(config)
        await server.serve()
    except Exception as e:
        logger.error("web_server_failed", error=str(e))
        print(f"!!! Web Server CRASHED: {e}")
        raise

async def main():
    logger.info("Starting Lumina Tarot Bot (New Architecture)", version="2.0")
    
    # Initialize bot with new architecture
    try:
        bot, dp = await setup_bot()
        logger.info("bot_setup_complete")
    except Exception as e:
        logger.error("bot_setup_failed", error=str(e))
        print(f"!!! Bot Setup Failed: {e}")
        return

    # Run both simultaneously
    bot_task = asyncio.create_task(start_bot_polling(bot, dp))
    web_task = asyncio.create_task(start_web())
    
    print(">>> System tasks launched. Waiting for events...")
    
    try:
        done, pending = await asyncio.wait(
            [bot_task, web_task], 
            return_when=asyncio.FIRST_EXCEPTION
        )
        for task in done:
            if task.exception():
                e = task.exception()
                logger.error("task_failed", error=str(e))
                print(f"!!! TASK FAILED: {e}")
    except Exception as e:
        logger.error("main_loop_error", error=str(e))
        print(f"!!! MAIN LOOP ERROR: {e}")
    finally:
        # Cleanup
        for task in pending:
            task.cancel()
        print(">>> System shutting down.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n>>> System stopped by user.")
    except SystemExit as e:
        print(f"\n!!! Caught SystemExit: {e}")
    except Exception as e:
        print(f"\n!!! Global Crash: {e}")
