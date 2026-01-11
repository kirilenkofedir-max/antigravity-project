import asyncio
from src.brain.nodes.router import router_chain
from langchain_core.messages import HumanMessage
import structlog

# Setup logging
structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ]
)

async def debug_router():
    print("--- Debugging Router Pydantic ---")
    test_input = "Tell me about The Fool card"
    try:
        print(f"Testing input: '{test_input}'")
        # Test directly with router_chain
        decision = await router_chain.ainvoke({"input": test_input})
        print(f"Decision: {decision}")
        print(f"Step: {decision.step}")
        
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_router())
