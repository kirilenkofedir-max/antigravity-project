from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.postgres import PostgresSaver
import asyncpg
import structlog

from src.brain.state import AgentState
from src.brain.nodes import router_node, chatbot_node, interpreter_node
from src.config import settings

logger = structlog.get_logger()

# Initialize checkpointer based on feature flag
async def get_checkpointer():
    """Get checkpointer instance (PostgresSaver or MemorySaver)."""
    if settings.USE_POSTGRES:
        try:
            # Create async connection
            conn = await asyncpg.connect(settings.PG_CONNECTION_STRING)
            checkpointer = PostgresSaver(conn)
            await checkpointer.setup()  # Create tables if they don't exist
            logger.info("checkpointer_initialized", type="PostgresSaver")
            return checkpointer
        except Exception as e:
            logger.error("postgres_checkpointer_failed", error=str(e))
            logger.warning("falling_back_to_memory_saver")
            return MemorySaver()
    else:
        logger.info("checkpointer_initialized", type="MemorySaver")
        return MemorySaver()

# Create the workflow
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("chatbot", chatbot_node)
workflow.add_node("interpreter", interpreter_node)

# Set conditional entry point (router decides where to go)
workflow.set_conditional_entry_point(
    router_node,
    {
        "chatbot": "chatbot",
        "interpreter": "interpreter"
    }
)

# Both chatbot and interpreter end the conversation
workflow.add_edge("chatbot", END)
workflow.add_edge("interpreter", END)

# Global graph instance
_graph = None

async def get_graph():
    """Get or create the compiled graph with checkpointer."""
    global _graph
    if _graph is None:
        checkpointer = await get_checkpointer()
        _graph = workflow.compile(checkpointer=checkpointer)
        logger.info("graph_compiled")
    return _graph

# For backward compatibility and initial imports
# This will be replaced by async version on first actual use
graph = workflow.compile(checkpointer=MemorySaver())
