"""
One-time script to ingest tarot_meanings.txt into pgvector database.
Run this after starting Docker containers.

Usage:
    python -m scripts.ingest_knowledge
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.brain.tools.knowledge import ingest_knowledge_file
from src.config import settings
import structlog

logger = structlog.get_logger()

async def main():
    logger.info("starting_ingestion", file=settings.KNOWLEDGE_FILE_PATH)
    
    if not settings.USE_POSTGRES:
        logger.error("postgres_disabled", message="Set USE_POSTGRES=true in .env to use vector search")
        print("\n❌ Error: USE_POSTGRES is set to false in .env")
        print("To use pgvector, update your .env file:")
        print("  USE_POSTGRES=true")
        print("\nThen restart Docker containers:")
        print("  docker-compose down")
        print("  docker-compose up -d")
        return
    
    try:
        print("🔮 Ingesting Tarot knowledge into vector database...")
        print(f"📖 Source: {settings.KNOWLEDGE_FILE_PATH}")
        print(f"🗄️  Database: {settings.PG_CONNECTION_STRING.split('@')[1]}")
        print()
        
        chunks_count = await ingest_knowledge_file()
        
        print(f"\n✅ Success! Ingested {chunks_count} text chunks.")
        print("🎯 Vector search is now ready for semantic queries.")
        print("\nYou can now:")
        print("  1. Start the bot: python -m src.main")
        print("  2. Ask about cards with typos or variations")
        print("  3. The bot will find relevant meanings using AI similarity")
        
    except FileNotFoundError as e:
        logger.error("file_not_found", error=str(e))
        print(f"\n❌ Error: {e}")
        print(f"Make sure {settings.KNOWLEDGE_FILE_PATH} exists.")
        
    except Exception as e:
        logger.error("ingestion_failed", error=str(e))
        print(f"\n❌ Ingestion failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Check Docker containers are running: docker ps")
        print("  2. Verify Postgres connection: docker exec -it tarot_postgres psql -U tarot -d tarot_bot")
        print("  3. Check .env has correct PG_CONNECTION_STRING")

if __name__ == "__main__":
    asyncio.run(main())
