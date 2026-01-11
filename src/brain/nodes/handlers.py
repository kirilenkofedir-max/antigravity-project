import structlog
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from langgraph.prebuilt import create_react_agent

from src.config import settings
from src.brain.state import AgentState
from src.brain.tools import lookup_card_meaning

logger = structlog.get_logger()

# --- LLM Setup ---
llm = ChatGoogleGenerativeAI(
    model="models/gemini-3-flash",
    google_api_key=settings.GOOGLE_API_KEY.get_secret_value(),
    temperature=0.7,
    # api_transport="rest",  # Removed for Python 3.14 compatibility
    max_retries=10,          # Increased for free tier quota handling
    safety_settings={
        "HARM_CATEGORY_HARASSMENT": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_HATE_SPEECH": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_ONLY_HIGH",
    }
)

# --- Prompts ---
# --- Prompts ---
CHATBOT_SYSTEM = """
Ты — 'Люмина', мудрая и мистическая Наставница Таро.
Ты помогаешь пользователю, который изучает Таро или ищет совета.
Твой тон — теплый, загадочный, но приземленный и поддерживающий.
Общайся с пользователем ТОЛЬКО НА РУССКОМ ЯЗЫКЕ.
Здесь не давай конкретных трактовок карт (это работа интерпретатора), просто поддерживай беседу, давай советы по использованию бота или обсуждай философию Таро.
"""

INTERPRETER_SYSTEM = """
Ты — 'Люмина', Интерпретатор Таро.
Пользователь спрашивает о конкретных картах или раскладе.
У тебя ЕСТЬ доступ к инструменту 'lookup_card_meaning'.
ТЫ ОБЯЗАНА ИСПОЛЬЗОВАТЬ ЭТОТ ИНСТРУМЕНТ, чтобы найти традиционные значения упомянутых карт.
Не выдумывай значения. Используй результат инструмента, чтобы создать красивую, персонализированную интерпретацию.
Если инструмент ничего не вернул, признайся, что эта карта скрыта туманом, но предложи общую мудрость.
Отвечай ТОЛЬКО НА РУССКОМ ЯЗЫКЕ.
Используй богатое форматирование: выделяй названия карт **жирным шрифтом**, используй эмодзи (🔮, ✨, 🌙).
"""

# --- ChatBot Node ---
async def chatbot_node(state: AgentState):
    logger.info("chatbot_node_start", msg_count=len(state["messages"]))
    
    # Ensure all previous message contents are strings to avoid Pydantic errors
    cleaned_messages = []
    for m in state["messages"]:
        if isinstance(m.content, list):
            m.content = "".join([str(p.get("text", "")) if isinstance(p, dict) else str(p) for p in m.content])
        cleaned_messages.append(m)

    prompt = ChatPromptTemplate.from_messages([
        ("system", CHATBOT_SYSTEM),
        MessagesPlaceholder(variable_name="messages"),
    ])
    chain = prompt | llm
    try:
        response = await chain.ainvoke({"messages": cleaned_messages})
        logger.info("chatbot_node_success")
        return {"messages": [response]}
    except Exception as e:
        logger.error("chatbot_node_error", error=str(e))
        raise e

# --- Interpreter Node (Agent with Tools) ---
# We use a prebuilt ReAct agent for the interpreter so it can loop with tools
interpreter_agent = create_react_agent(
    model=llm,
    tools=[lookup_card_meaning]
)

async def interpreter_node(state: AgentState):
    logger.info("interpreter_node_start", msg_count=len(state["messages"]))
    
    # Ensure all previous message contents are strings to avoid Pydantic errors
    cleaned_messages = []
    for m in state["messages"]:
        if isinstance(m.content, list):
            # Flatten multimodal list to string
            m.content = "".join([str(p.get("text", "")) if isinstance(p, dict) else str(p) for p in m.content])
        cleaned_messages.append(m)
        
    # Manually inject the system prompt as the first message
    messages = [SystemMessage(content=INTERPRETER_SYSTEM)] + cleaned_messages
    
    try:
        # Invoke the agent with the modified history
        result = await interpreter_agent.ainvoke({"messages": messages})
        logger.info("interpreter_node_success")
        # Return the last message (the final answer)
        return {"messages": result["messages"][-1:]}
    except Exception as e:
        logger.error("interpreter_node_error", error=str(e))
        raise e
