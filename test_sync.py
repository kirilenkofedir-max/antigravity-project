from src.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
import structlog
import sys

# Simple logger
logger = structlog.get_logger()

def test_sync():
    print("--- Synchronous LangChain Gemini Test ---")
    api_key = settings.GOOGLE_API_KEY.get_secret_value()
    print(f"Using Key: {api_key[:5]}...{api_key[-5:]}")
    
    try:
        print("Initializing LLM...")
        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            google_api_key=api_key,
            temperature=0,
            api_transport="rest"
        )
        
        print("Calling invoke()...")
        # Use short timeout if possible, but langchain-google-genai might not expose it easily here
        response = llm.invoke("Hi, respond with 'OK'")
        
        print(f"SUCCESS! Response: {response.content}")
        return True
    except Exception as e:
        print(f"FAILED! Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_sync()
    print("Test script finished.")
