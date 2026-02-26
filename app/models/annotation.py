from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Annotation(Base):
    __tablename__ = "annotations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sql_history_id = Column(Integer, ForeignKey("sql_histories.id"), nullable=False)
    is_correct = Column(Boolean, nullable=False)
    feedback = Column(Text, nullable=True)
    corrected_sql = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="annotations")
    sql_history = relationship("SQLHistory", back_populates="annotations")
