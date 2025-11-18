from sqlalchemy import Column, Integer, Boolean, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserSwipe(Base):
    """User swipe model"""
    __tablename__ = "user_swipes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    did_like = Column(Boolean, nullable=False)
    swiped_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="swipes")
    job = relationship("Job", back_populates="swipes")

    # Unique constraint: one swipe per user per job
    __table_args__ = (
        UniqueConstraint('user_id', 'job_id', name='unique_user_job_swipe'),
    )

    def __repr__(self):
        return f"<UserSwipe(user_id={self.user_id}, job_id={self.job_id}, did_like={self.did_like})>"
