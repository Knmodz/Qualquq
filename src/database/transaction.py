from sqlalchemy.orm import Session
from src.models.transaction import Transaction
from src.database.connection import get_db
from datetime import datetime


async def create_transaction(
    user_id: int,
    transaction_type: str,
    amount: float,
    description: str = "",
    card_id: int = None,
) -> Transaction:
    """Create new transaction"""
    db = get_db()
    transaction = Transaction(
        user_id=user_id,
        card_id=card_id,
        type=transaction_type,
        amount=amount,
        description=description,
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    db.close()
    return transaction


async def get_transactions(user_id: int, limit: int = 10) -> list[Transaction]:
    """Get user transactions"""
    db = get_db()
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id
    ).order_by(Transaction.created_at.desc()).limit(limit).all()
    db.close()
    return transactions