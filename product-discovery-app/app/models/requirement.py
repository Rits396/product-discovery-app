from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    question_key = Column(String(100), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50), default="text")  # text, multiple_choice, checkbox
    options = Column(JSON, nullable=True)  # For multiple choice/checkbox questions
    answer = Column(Text, nullable=True)
    category = Column(String(100), default="general")  # functional, non_functional, user_stories, etc.
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="requirements")

    def __repr__(self):
        return f"<Requirement(id={self.id}, key='{self.question_key}')>"

