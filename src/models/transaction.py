from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Transaction(Base):
    """Financial transactions"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=True)
    
    type = Column(String(50))  # purchase, refund, deposit, withdrawal
    amount = Column(Float, nullable=False)
    description = Column(Text)
    status = Column(String(50), default="pending")  # pending, completed, failed
    
    reference_id = Column(String(100), unique=True, nullable=True, index=True)
    gateway_response = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Transaction {self.id} - {self.type}>"


class Order(Base):
    """Purchase orders"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("card_products.id"), nullable=False)
    
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    quantity = Column(Integer, default=1)
    unit_price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    
    status = Column(String(50), default="pending")  # pending, processing, completed, failed, refunded
    payment_method = Column(String(50))  # card, pix, boleto, transfer
    
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Order {self.order_number}>"