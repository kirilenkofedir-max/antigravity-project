"""
Database models for Lumina Tarot Bot.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class User(Base):
    """User model for storing user information."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    is_premium = Column(Boolean, default=False)
    readings_count = Column(Integer, default=0)
    readings_limit = Column(Integer, default=10)  # Free tier limit
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_active = Column(DateTime(timezone=True), onupdate=func.now())


class Reading(Base):
    """Reading history model."""
    __tablename__ = "readings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    spread_type = Column(String(50), nullable=False)
    question = Column(Text, nullable=True)
    cards = Column(JSON, nullable=True)  # List of card names
    interpretation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
