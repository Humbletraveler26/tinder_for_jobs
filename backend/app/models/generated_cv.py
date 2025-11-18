from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class GeneratedCV(Base):
    """Generated CV model"""
    __tablename__ = "generated_cvs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    gcs_path_to_pdf = Column(String(1000), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="generated_cvs")
    job = relationship("Job", back_populates="generated_cvs")

    def __repr__(self):
        return f"<GeneratedCV(id={self.id}, user_id={self.user_id}, job_id={self.job_id})>"
