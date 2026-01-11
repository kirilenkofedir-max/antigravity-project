import asyncio
from langchain_core.messages import HumanMessage
from src.brain.graph import graph

async def test_chat():
    print("--- Testing Tarot Bot Brain ---")
    
    # Test 1: Chit Chat
    print("\n[User]: Hello, are you a real person?")
    async for event in graph.astream(
        {"messages": [HumanMessage(content="Hello, are you a real person?")]},
        config={"configurable": {"thread_id": "test_1"}}
    ):
        for key, value in event.items():
            print(f"[{key}]:", value.get("messages")[-1].content if value.get("messages") else "Working...")

    # Test 2: Interpretation
    print("\n[User]: What does the Ace of Cups mean?")
    async for event in graph.astream(
        {"messages": [HumanMessage(content="What does the Ace of Cups mean?")]},
        config={"configurable": {"thread_id": "test_1"}}
    ):
        for key, value in event.items():
            print(f"[{key}]:", value.get("messages")[-1].content if value.get("messages") else "Working...")

if __name__ == "__main__":
    asyncio.run(test_chat())
