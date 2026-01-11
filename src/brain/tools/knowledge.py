"""
Advanced RAG system using pgvector for semantic search.
Replaces simple text search with vector similarity search.
"""
import os
import structlog
from typing import Optional
from langchain_core.tools import tool
from langchain_community.vectorstores import PGVector
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.config import settings

logger = structlog.get_logger()

# Global vector store instance
_vector_store: Optional[PGVector] = None

def get_vector_store() -> PGVector:
    """Get or create vector store instance."""
    global _vector_store
    
    if _vector_store is None:
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.GOOGLE_API_KEY.get_secret_value()
        )
        
        _vector_store = PGVector(
            connection_string=settings.PG_CONNECTION_STRING,
            embedding_function=embeddings,
            collection_name="tarot_knowledge",
            use_jsonb=True
        )
    
    return _vector_store

async def ingest_knowledge_file():
    """
    One-time ingestion of tarot_meanings.txt into vector database.
    Call this from scripts/ingest_knowledge.py
    """
    file_path = settings.KNOWLEDGE_FILE_PATH
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Knowledge file not found: {file_path}")
    
    logger.info("ingesting_knowledge", file=file_path)
    
    # Read file
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""],
        length_function=len
    )
    
    chunks = splitter.split_text(content)
    logger.info("text_split", total_chunks=len(chunks))
    
    # Create embeddings and store
    vector_store = get_vector_store()
    
    # Add texts with metadata
    metadatas = [{"source": "tarot_meanings.txt", "chunk_id": i} for i in range(len(chunks))]
    await vector_store.aadd_texts(texts=chunks, metadatas=metadatas)
    
    logger.info("ingestion_complete", chunks_stored=len(chunks))
    return len(chunks)

@tool
async def lookup_card_meaning(query: str) -> str:
    """
    Search for Tarot card interpretations using semantic similarity.
    This tool uses vector search to find relevant card meanings even with typos or variations.
    
    Args:
        query: The name of the card or concept to search for (e.g., "Туз Пентаклей", "Ace of Pentacles").
    
    Returns:
        Relevant excerpts from the Tarot knowledge base.
    """
    if not settings.USE_POSTGRES:
        # Fallback to simple text search if pgvector not enabled
        return await _simple_text_search(query)
    
    try:
        vector_store = get_vector_store()
        
        # Semantic search with top-k results
        results = await vector_store.asimilarity_search(
            query=query,
            k=3  # Return top 3 most relevant chunks
        )
        
        if not results:
            logger.warning("no_results_found", query=query)
            return f"Could not find information about '{query}' in the grimoire."
        
        # Combine results
        combined = "\n\n---\n\n".join([doc.page_content for doc in results])
        
        logger.info("rag_search_success", query=query, results_count=len(results))
        return f"Found the following in the grimoire regarding '{query}':\n\n{combined}"
        
    except Exception as e:
        logger.error("rag_search_error", error=str(e), query=query)
        # Fallback to simple search on error
        return await _simple_text_search(query)

async def _simple_text_search(query: str) -> str:
    """Fallback simple text search when pgvector is not available."""
    file_path = settings.KNOWLEDGE_FILE_PATH
    
    if not os.path.exists(file_path):
        return "Knowledge file not found."
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        query_lower = query.lower()
        content_lower = content.lower()
        
        start_idx = content_lower.find(query_lower)
        
        if start_idx == -1:
            return f"Could not find exact match for '{query}' in the grimoire."
        
        # Extract window
        window_size = 1000  # Reduced from 3000 to stay within free tier TPM limits
        actual_start = content.rfind('\n', 0, start_idx)
        if actual_start == -1:
            actual_start = 0
        
        end_idx = min(len(content), actual_start + window_size)
        actual_end = content.find('\n', end_idx)
        if actual_end != -1:
            end_idx = actual_end
        
        extracted_text = content[actual_start:end_idx]
        
        return f"Found the following in the grimoire regarding '{query}':\n\n{extracted_text}\n..."
        
    except Exception as e:
        return f"Error reading knowledge base: {str(e)}"
