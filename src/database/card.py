from sqlalchemy.orm import Session
from src.models.card import Card, CardProduct
from src.database.connection import get_db


async def get_cards(user_id: int) -> list[Card]:
    """Get all cards for a user"""
    db = get_db()
    cards = db.query(Card).filter(Card.user_id == user_id).all()
    db.close()
    return cards


async def create_card(
    user_id: int,
    product_id: int,
    card_number: str,
    expiry_date: str,
    balance: float,
) -> Card:
    """Create new card"""
    db = get_db()
    card = Card(
        user_id=user_id,
        product_id=product_id,
        card_number=card_number,
        last_four=card_number[-4:],
        expiry_date=expiry_date,
        balance=balance,
    )
    db.add(card)
    db.commit()
    db.refresh(card)
    db.close()
    return card