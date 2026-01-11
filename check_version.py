import langgraph
import inspect
from langgraph.prebuilt import create_react_agent

try:
    print(f"LangGraph Version: {langgraph.__package__}") 
    # __version__ might not be exposed in some packages, but let's try
except:
    pass

try:
    import importlib.metadata
    print(f"Installed Version: {importlib.metadata.version('langgraph')}")
except:
    pass

print(f"Signature: {inspect.signature(create_react_agent)}")
