from src.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import asyncio
import structlog

# Simple logger for test
logger = structlog.get_logger()

async def test_minimal():
    print("--- Minimal LangChain Gemini Test ---")
    api_key = settings.GOOGLE_API_KEY.get_secret_value()
    print(f"Using Key: {api_key[:5]}...{api_key[-5:]}")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        google_api_key=api_key,
        temperature=0
    )
    
    print("Sending message...")
    try:
        # Use simple string first
        response = await llm.ainvoke("Hi, respond with 'READY'")
        print(f"SUCCESS! Response: {response.content}")
        return True
    except Exception as e:
        print(f"FAILED! Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_minimal())
