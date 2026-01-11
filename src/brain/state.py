from typing import Annotated, TypedDict, List
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    """
    The state of the Tarot Agent.
    
    Attributes:
        messages: The history of the conversation.
        user_mood: An inferred mood of the user (e.g., 'anxious', 'curious', 'skeptical').
        current_context: Context about the current reading or topic.
    """
    messages: Annotated[List[BaseMessage], add_messages]
    user_mood: str | None
    current_context: str | None
