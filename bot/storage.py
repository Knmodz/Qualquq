"""In-memory + JSON-backed storage for products, stock and orders.

This is a lightweight store meant for the mock/demo phase. For production it
should be replaced by a real database and the card stock should be issued on
demand through the authorized institution's API instead of a static list.
"""

from __future__ import annotations

import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    description: str
    price_cents: int
    face_value_cents: int


@dataclass
class Order:
    id: str
    user_id: int
    username: str
    product_id: str
    product_name: str
    price_cents: int
    status: str  # "pending" | "paid" | "delivered" | "cancelled"
    card_code: str | None = None
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.username,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "price_cents": self.price_cents,
            "status": self.status,
            "card_code": self.card_code,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Order:
        return cls(**data)


class OutOfStockError(RuntimeError):
    pass


class InsufficientBalanceError(RuntimeError):
    pass


@dataclass
class Wallet:
    user_id: int
    balance_cents: int = 0
    points: int = 0
    role: str = "Usuário"

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "balance_cents": self.balance_cents,
            "points": self.points,
            "role": self.role,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Wallet:
        return cls(**data)


class Store:
    """Thread-safe store. python-telegram-bot runs handlers in one event loop,
    but background jobs may touch the store too, so we guard with a lock."""

    def __init__(self, catalog_path: Path, orders_path: Path, wallets_path: Path | None = None):
        self._catalog_path = catalog_path
        self._orders_path = orders_path
        self._wallets_path = wallets_path or (catalog_path.parent / "wallets.json")
        self._state_path = catalog_path.parent / "state.json"
        self._lock = threading.RLock()
        self._products: dict[str, Product] = {}
        self._stock: dict[str, list[str]] = {}
        self._orders: dict[str, Order] = {}
        self._wallets: dict[int, Wallet] = {}
        self._load()

    # ---- loading / persistence -------------------------------------------------
    def _load(self) -> None:
        raw = json.loads(self._catalog_path.read_text(encoding="utf-8"))
        for item in raw["products"]:
            self._products[item["id"]] = Product(
                id=item["id"],
                name=item["name"],
                description=item["description"],
                price_cents=int(item["price_cents"]),
                face_value_cents=int(item["face_value_cents"]),
            )
            self._stock[item["id"]] = list(item.get("stock", []))

        # Runtime stock overrides the seed if present (so we never mutate catalog.json).
        if self._state_path.exists():
            state = json.loads(self._state_path.read_text(encoding="utf-8"))
            for pid, codes in state.get("stock", {}).items():
                if pid in self._stock:
                    self._stock[pid] = list(codes)

        if self._orders_path.exists():
            data = json.loads(self._orders_path.read_text(encoding="utf-8"))
            for o in data.get("orders", []):
                order = Order.from_dict(o)
                self._orders[order.id] = order

        if self._wallets_path.exists():
            data = json.loads(self._wallets_path.read_text(encoding="utf-8"))
            for w in data.get("wallets", []):
                wallet = Wallet.from_dict(w)
                self._wallets[wallet.user_id] = wallet

    def _persist_stock(self) -> None:
        self._state_path.write_text(
            json.dumps({"stock": self._stock}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _persist_orders(self) -> None:
        data = {"orders": [o.to_dict() for o in self._orders.values()]}
        self._orders_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _persist_wallets(self) -> None:
        data = {"wallets": [w.to_dict() for w in self._wallets.values()]}
        self._wallets_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    # ---- wallets ---------------------------------------------------------------
    def get_wallet(self, user_id: int) -> Wallet:
        with self._lock:
            wallet = self._wallets.get(user_id)
            if wallet is None:
                wallet = Wallet(user_id=user_id)
                self._wallets[user_id] = wallet
                self._persist_wallets()
            return wallet

    def add_balance(self, user_id: int, cents: int) -> Wallet:
        with self._lock:
            wallet = self.get_wallet(user_id)
            wallet.balance_cents += cents
            self._persist_wallets()
            return wallet

    # ---- products --------------------------------------------------------------
    def list_products(self) -> list[Product]:
        with self._lock:
            return list(self._products.values())

    def get_product(self, product_id: str) -> Product | None:
        with self._lock:
            return self._products.get(product_id)

    def stock_count(self, product_id: str) -> int:
        with self._lock:
            return len(self._stock.get(product_id, []))

    def add_stock(self, product_id: str, codes: list[str]) -> int:
        with self._lock:
            if product_id not in self._products:
                raise KeyError(product_id)
            self._stock.setdefault(product_id, []).extend(codes)
            self._persist_stock()
            return len(self._stock[product_id])

    # ---- orders ----------------------------------------------------------------
    def create_order(self, user_id: int, username: str, product: Product) -> Order:
        with self._lock:
            order = Order(
                id=uuid.uuid4().hex[:10],
                user_id=user_id,
                username=username,
                product_id=product.id,
                product_name=product.name,
                price_cents=product.price_cents,
                status="pending",
            )
            self._orders[order.id] = order
            self._persist_orders()
            return order

    def get_order(self, order_id: str) -> Order | None:
        with self._lock:
            return self._orders.get(order_id)

    def list_orders(self, limit: int = 20) -> list[Order]:
        with self._lock:
            ordered = sorted(self._orders.values(), key=lambda o: o.created_at, reverse=True)
            return ordered[:limit]

    def mark_paid_and_fulfill(self, order_id: str) -> Order:
        """Confirm payment and atomically reserve a card code from stock."""
        with self._lock:
            order = self._orders[order_id]
            if order.status in ("paid", "delivered"):
                return order
            codes = self._stock.get(order.product_id, [])
            if not codes:
                raise OutOfStockError(order.product_id)
            order.card_code = codes.pop(0)
            order.status = "delivered"
            self._persist_stock()
            self._persist_orders()
            return order

    def purchase_with_balance(self, user_id: int, username: str, product: Product) -> Order:
        """Atomically debit the wallet, reserve a card code and award points."""
        with self._lock:
            wallet = self.get_wallet(user_id)
            if wallet.balance_cents < product.price_cents:
                raise InsufficientBalanceError(product.id)
            codes = self._stock.get(product.id, [])
            if not codes:
                raise OutOfStockError(product.id)
            wallet.balance_cents -= product.price_cents
            wallet.points += product.price_cents // 1000  # 1 ponto a cada R$10
            order = Order(
                id=uuid.uuid4().hex[:10],
                user_id=user_id,
                username=username,
                product_id=product.id,
                product_name=product.name,
                price_cents=product.price_cents,
                status="delivered",
                card_code=codes.pop(0),
            )
            self._orders[order.id] = order
            self._persist_stock()
            self._persist_orders()
            self._persist_wallets()
            return order

    def cancel_order(self, order_id: str) -> Order:
        with self._lock:
            order = self._orders[order_id]
            if order.status == "pending":
                order.status = "cancelled"
                self._persist_orders()
            return order
