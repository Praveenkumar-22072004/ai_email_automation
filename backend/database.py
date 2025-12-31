from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class EmailLog(Base):
    __tablename__ = "email_logs"
    
    id = Column(String, primary_key=True)  # Gmail message ID
    subject = Column(String, nullable=False)
    sender = Column(String, nullable=False)
    date = Column(String, nullable=False)
    snippet = Column(Text)
    body = Column(Text)
    priority = Column(String, nullable=False)  # High, Medium, Low
    ai_reply = Column(Text)
    ai_reasoning = Column(Text)
    user_modified_reply = Column(Text)  # If user edited the AI reply
    reply_sent = Column(String, default="pending")  # pending, sent, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://username:password@localhost:5432/email_automation")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    Base.metadata.create_all(bind=engine)
