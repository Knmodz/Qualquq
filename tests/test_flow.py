"""Smoke tests for the storage/purchase flow (no Telegram network required)."""

from __future__ import annotations

import json
from pathlib import Path

from bot.money import format_cents
from bot.payments import MockPaymentProvider, get_provider
from bot.storage import OutOfStockError, Store


def _make_store(tmp: Path) -> Store:
    catalog = {
        "products": [
            {
                "id": "c50",
                "name": "Cartão R$50",
                "description": "Teste",
                "price_cents": 5500,
                "face_value_cents": 5000,
                "stock": ["CODE-A"],
            },
            {
                "id": "c100",
                "name": "Cartão R$100",
                "description": "Teste",
                "price_cents": 10000,
                "face_value_cents": 10000,
                "stock": [],
            },
        ]
    }
    catalog_path = tmp / "catalog.json"
    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
    return Store(catalog_path, tmp / "orders.json")


def test_money_formatting():
    assert format_cents(5500, "BRL") == "R$55,00"
    assert format_cents(123456, "BRL") == "R$1.234,56"


def test_purchase_fulfills_and_decrements_stock(tmp_path: Path):
    store = _make_store(tmp_path)
    product = store.get_product("c50")
    assert product is not None
    assert store.stock_count("c50") == 1

    order = store.create_order(42, "alice", product)
    assert order.status == "pending"

    delivered = store.mark_paid_and_fulfill(order.id)
    assert delivered.status == "delivered"
    assert delivered.card_code == "CODE-A"
    assert store.stock_count("c50") == 0


def test_out_of_stock_raises(tmp_path: Path):
    store = _make_store(tmp_path)
    product = store.get_product("c100")
    assert product is not None
    order = store.create_order(7, "bob", product)
    try:
        store.mark_paid_and_fulfill(order.id)
    except OutOfStockError:
        pass
    else:
        raise AssertionError("esperava OutOfStockError")


def test_fulfill_is_idempotent(tmp_path: Path):
    store = _make_store(tmp_path)
    product = store.get_product("c50")
    order = store.create_order(1, "carol", product)
    first = store.mark_paid_and_fulfill(order.id)
    second = store.mark_paid_and_fulfill(order.id)
    assert first.card_code == second.card_code
    assert store.stock_count("c50") == 0


def test_state_persists_across_reload(tmp_path: Path):
    store = _make_store(tmp_path)
    product = store.get_product("c50")
    order = store.create_order(1, "dave", product)
    store.mark_paid_and_fulfill(order.id)

    reloaded = Store(tmp_path / "catalog.json", tmp_path / "orders.json")
    assert reloaded.stock_count("c50") == 0
    assert reloaded.get_order(order.id).status == "delivered"


def test_provider_factory():
    assert isinstance(get_provider("mock"), MockPaymentProvider)
    assert get_provider("mock").is_paid("anything") is True


def _config(**kw):
    from bot.config import Config

    defaults = dict(
        bot_token="x",
        admin_ids=frozenset(),
        payment_provider="mock",
        currency="BRL",
        required_group_chat="",
        required_group_url="",
    )
    defaults.update(kw)
    return Config(**defaults)


def test_membership_disabled_by_default():
    cfg = _config()
    assert cfg.membership_required is False


def test_required_group_chat_id_parsing():
    assert _config(required_group_chat="@loja").required_group_chat_id == "@loja"
    assert _config(required_group_chat="-1001234567890").required_group_chat_id == -1001234567890
    assert _config(required_group_chat="@loja").membership_required is True


def test_is_member_skips_when_gating_off():
    import asyncio

    from bot.membership import is_member

    assert asyncio.run(is_member(bot=None, config=_config(), user_id=1)) is True
