import asyncio
import structlog
from src.brain.graph import get_graph
from src.config import settings

# Mock logger
logger = structlog.get_logger()

async def test_reading():
    print("Testing Graph Invocation...")
    try:
        graph = await get_graph()
        user_id = 458214370
        spread_type = "daily"
        prompt = "test prompt"
        
        config = {"configurable": {"thread_id": str(user_id)}}
        
        print(f"Invoking graph for user {user_id}...")
        result = await graph.ainvoke(
            {"messages": [("user", prompt)]},
            config
        )
        
        content = result["messages"][-1].content
        print(f"Graph Result Success: {content[:100]}...")
        
    except Exception as e:
        print(f"Graph Invocation FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_reading())
