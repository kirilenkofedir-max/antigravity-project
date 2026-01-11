import sqlite3
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

DB_PATH = Path("data/tarot_history.db")

def init_db():
    """Initialize the SQLite database."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            spread_type TEXT NOT NULL,
            question TEXT,
            cards TEXT NOT NULL, -- JSON stored as string
            interpretation TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    logger.info("History database initialized.")

def save_reading(user_id: int, spread_type: str, cards: List[str], interpretation: str):
    """Save a completed reading to history."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cards_json = json.dumps(cards, ensure_ascii=False)
        
        cursor.execute("""
            INSERT INTO readings (user_id, spread_type, cards, interpretation)
            VALUES (?, ?, ?, ?)
        """, (user_id, spread_type, cards_json, interpretation))
        
        conn.commit()
        conn.close()
        logger.info(f"Saved reading for user {user_id}")
    except Exception as e:
        logger.error(f"Failed to save reading: {e}")

def get_user_history(user_id: int, limit: int = 10) -> List[Dict]:
    """Retrieve reading history for a user."""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, spread_type, cards, interpretation, created_at
            FROM readings
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_id, limit))
        
        rows = cursor.fetchall()
        history = []
        
        for row in rows:
            history.append({
                "id": row["id"],
                "spread_type": row["spread_type"],
                "cards": json.loads(row["cards"]),
                "interpretation": row["interpretation"],
                "created_at": row["created_at"]
            })
            
        conn.close()
        return history
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        return []

# Initialize on module import
init_db()
