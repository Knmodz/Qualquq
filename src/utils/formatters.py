from datetime import datetime


def format_currency(value: float) -> str:
    """Format value as Brazilian currency"""
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_date(date: datetime) -> str:
    """Format date to Brazilian format"""
    return date.strftime("%d/%m/%Y %H:%M:%S")