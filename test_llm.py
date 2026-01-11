import asyncio
from src.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

async def test_llm():
    print("Testing LLM connectivity...")
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            google_api_key=settings.GOOGLE_API_KEY.get_secret_value()
        )
        response = await llm.ainvoke([HumanMessage(content="Hello, respond with 'OK' if you see this.")])
        print(f"Response: {response.content}")
    except Exception as e:
        print(f"Error: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_llm())
