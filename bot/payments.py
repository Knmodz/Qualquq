"""Payment provider abstraction.

The mock provider simulates an instant payment so the full purchase flow can be
exercised without real money. A real provider (e.g. Mercado Pago / Pix) should
implement the same interface: create a charge and report when it is paid.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Charge:
    charge_id: str
    order_id: str
    amount_cents: int
    # For real providers this carries the Pix copy-paste code or a checkout URL.
    payload: str


class PaymentProvider(Protocol):
    name: str

    def create_charge(self, order_id: str, amount_cents: int) -> Charge: ...

    def is_paid(self, charge_id: str) -> bool: ...


class MockPaymentProvider:
    """Approves every charge immediately. For local testing only."""

    name = "mock"

    def create_charge(self, order_id: str, amount_cents: int) -> Charge:
        return Charge(
            charge_id=f"mock-{order_id}",
            order_id=order_id,
            amount_cents=amount_cents,
            payload="PAGAMENTO SIMULADO — toque em 'Já paguei' para concluir.",
        )

    def is_paid(self, charge_id: str) -> bool:
        return True


def get_provider(name: str) -> PaymentProvider:
    if name == "mock":
        return MockPaymentProvider()
    raise ValueError(
        f"Provedor de pagamento '{name}' não suportado ainda. Use PAYMENT_PROVIDER=mock."
    )
