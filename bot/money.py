"""Helpers for formatting monetary values stored as integer cents."""

from __future__ import annotations

_SYMBOLS = {"BRL": "R$", "USD": "$", "EUR": "€"}


def format_cents(cents: int, currency: str = "BRL") -> str:
    symbol = _SYMBOLS.get(currency.upper(), currency.upper() + " ")
    value = cents / 100
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{symbol}{formatted}"
