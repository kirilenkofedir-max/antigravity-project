import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from src.config import settings
import structlog

async def debug_history():
    print("--- Debugging Gemini History Pydantic ---")
    
    llm = ChatGoogleGenerativeAI(
        model="models/gemini-2.5-flash",
        google_api_key=settings.GOOGLE_API_KEY.get_secret_value(),
        temperature=0.7,
        api_transport="rest"
    )
    
    # Simulate history
    history = [
        HumanMessage(content="Hello!"),
        AIMessage(content="Hi there! How can I help you today?"),
        HumanMessage(content="Tell me more about Tarot.")
    ]
    
    try:
        print("Invoking LLM with history...")
        response = await llm.ainvoke(history)
        print(f"SUCCESS: {response.content[:50]}...")
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_history())
