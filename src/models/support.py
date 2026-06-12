from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class SupportTicket(Base):
    """Support tickets"""
    __tablename__ = "support_tickets"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    ticket_number = Column(String(50), unique=True, nullable=False, index=True)
    category = Column(String(100))  # account, card, transaction, other
    subject = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    
    status = Column(String(50), default="open")  # open, in_progress, resolved, closed
    priority = Column(String(50), default="normal")  # low, normal, high, urgent
    
    response = Column(Text, nullable=True)
    responded_by = Column(String(255), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<SupportTicket {self.ticket_number}>"