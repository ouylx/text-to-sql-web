from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class SQLHistory(Base):
    __tablename__ = "sql_histories"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(100), index=True, nullable=False)
    natural_query = Column(Text, nullable=False)
    generated_sql = Column(Text, nullable=False)
    execution_result = Column(Text, nullable=True)
    execution_time = Column(Float, nullable=True)
    is_correct = Column(Boolean, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="sql_histories")
    annotations = relationship("Annotation", back_populates="sql_history", cascade="all, delete-orphan")
