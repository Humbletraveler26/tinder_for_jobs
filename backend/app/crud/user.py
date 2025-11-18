from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import get_password_hash
from typing import Optional


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID"""
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, email: str, password: str) -> User:
    """Create a new user"""
    hashed_password = get_password_hash(password)
    db_user = User(email=email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user_base_cv(db: Session, user_id: int, gcs_path: str) -> User:
    """Update user's base CV path"""
    user = get_user_by_id(db, user_id)
    if user:
        user.base_cv_gcs_path = gcs_path
        db.commit()
        db.refresh(user)
    return user
