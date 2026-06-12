from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ARRAY
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User model for database"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False, index=True)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=False)
    last_name = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True, unique=True)
    cpf = Column(String(11), nullable=True, unique=True)
    
    # Account Info
    balance = Column(Float, default=0.0)
    points = Column(Float, default=0.0)
    status = Column(String(50), default="active")  # active, suspended, blocked
    is_verified = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<User {self.telegram_id} - {self.first_name}>"