from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class CardProduct(Base):
    """Card products/tiers"""
    __tablename__ = "card_products"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)  # CLASSIC, GOLD, PLATINUM, BLACK
    description = Column(String(500))
    min_value = Column(Float, nullable=False)  # 200.00 for CLASSIC
    max_value = Column(Float, nullable=False)
    price = Column(Float, nullable=False)  # Commission/fee
    benefits = Column(String(1000))
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<CardProduct {self.name}>"


class Card(Base):
    """Issued cards"""
    __tablename__ = "cards"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("card_products.id"), nullable=False)
    
    card_number = Column(String(16), unique=True, nullable=False, index=True)
    last_four = Column(String(4), nullable=False)
    expiry_date = Column(String(7))  # MM/YY
    cvv_hash = Column(String(255))  # Hashed
    
    balance = Column(Float, default=0.0)
    status = Column(String(50), default="active")  # active, blocked, expired
    is_physical = Column(Boolean, default=False)
    
    issued_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    last_used = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Card {self.last_four}>"