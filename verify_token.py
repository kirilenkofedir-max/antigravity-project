import asyncio
from aiogram import Bot
from src.config import settings

async def verify_bot():
    print("--- Verifying Bot Token ---")
    token = settings.TELEGRAM_BOT_TOKEN.get_secret_value()
    print(f"Token (first 10): {token[:10]}...")
    
    bot = Bot(token=token)
    try:
        me = await bot.get_me()
        print(f"SUCCESS! Bot Info: @{me.username} (ID: {me.id})")
        return True
    except Exception as e:
        print(f"FAILED! Error: {str(e)}")
        return False
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(verify_bot())
