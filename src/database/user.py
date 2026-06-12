from sqlalchemy.orm import Session
from src.models.user import User
from src.database.connection import get_db


async def get_user(telegram_id: int) -> User | None:
    """Get user by telegram_id"""
    db = get_db()
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    db.close()
    return user


async def create_user(
    telegram_id: int,
    first_name: str,
    last_name: str = "",
    username: str = None,
) -> User:
    """Create new user"""
    db = get_db()
    user = User(
        telegram_id=telegram_id,
        first_name=first_name,
        last_name=last_name,
        username=username,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    return user


async def update_user(telegram_id: int, **kwargs) -> User | None:
    """Update user information"""
    db = get_db()
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if user:
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        db.commit()
        db.refresh(user)
    db.close()
    return user