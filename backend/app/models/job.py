from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Job(Base):
    """Job model"""
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    company_name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    original_url = Column(String(1000), nullable=False, unique=True)
    scraped_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    swipes = relationship("UserSwipe", back_populates="job", cascade="all, delete-orphan")
    generated_cvs = relationship("GeneratedCV", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Job(id={self.id}, title='{self.title}', company='{self.company_name}')>"
