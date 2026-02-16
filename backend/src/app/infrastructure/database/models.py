from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

class BookModel(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    author = Column(String(255))
    content_summary = Column(Text)
    
    # 384 dimensions for 'all-MiniLM-L6-v2' (Hugging Face)
    # 4096 dimensions if using full Llama 3 embeddings
    embedding = Column(Vector(384)) 
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())