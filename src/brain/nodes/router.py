import structlog
from typing import Literal
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from pydantic import BaseModel, Field

from src.config import settings
from src.brain.state import AgentState

logger = structlog.get_logger()

# Define the structure for the router's output
class Route(BaseModel):
    step: Literal["interpreter", "chatbot"] = Field(
        description="The next step in the conversation flow."
    )

system_prompt = """
You are the Router for a Tarot Bot.
If the user's message is asking for the meaning of a card, a spread interpretation, or specific tarot knowledge, route to 'interpreter'.
If the user is just saying hello, asking how you work, or chitchatting, route to 'chatbot'.
"""

route_prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}")
])

llm = ChatGoogleGenerativeAI(
    model="models/gemini-2.5-flash-lite", 
    google_api_key=settings.GOOGLE_API_KEY.get_secret_value(),
    temperature=0,
    # api_transport="rest",  # Removed for Python 3.14 compatibility
    max_retries=10,          # Increased for free tier quota handling
    safety_settings={
        "HARM_CATEGORY_HARASSMENT": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_HATE_SPEECH": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_ONLY_HIGH",
    }
)

router_chain = route_prompt | llm.with_structured_output(Route)

def get_text_content(content):
    """Ensure content is a string, even if it's a list from Gemini."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in content])
    return str(content)

async def router_node(state: AgentState) -> Literal["interpreter", "chatbot"]:
    """
    Decides where to route the user's message.
    """
    messages = state["messages"]
    last_message = get_text_content(messages[-1].content)
    logger.info("router_node_start", text=last_message[:50])
    print(f"DEBUG: router_node processing: {last_message[:50]}...")
    
    try:
        # 1. Try primary structured output
        try:
            decision = await router_chain.ainvoke({"input": last_message})
            if hasattr(decision, "step"):
                res = decision.step
            elif isinstance(decision, dict) and "step" in decision:
                res = decision["step"]
            else:
                raise ValueError(f"Unknown decision format: {decision}")
                
            logger.info("router_node_decision", step=res)
            print(f"DEBUG: router_node decision: {res}")
            return res
        except Exception as e:
            print(f"DEBUG ROUTER PRIMARY FAILED: {str(e)}")
            # 2. Fallback to raw parsing if structured output fails
            print("DEBUG: Falling back to raw content parsing...")
            raw_chain = route_prompt | llm
            raw_response = await raw_chain.ainvoke({"input": last_message})
            content = raw_response.content.lower()
            print(f"DEBUG RAW CONTENT: {content}")
            
            if "interpreter" in content:
                print("DEBUG: Guessing 'interpreter' from raw content")
                return "interpreter"
            else:
                print("DEBUG: Guessing 'chatbot' from raw content")
                return "chatbot"
                
    except Exception as e:
        logger.error("router_node_error", error=str(e))
        print(f"DEBUG CRITICAL ROUTER ERROR: {str(e)}")
        return "chatbot"
