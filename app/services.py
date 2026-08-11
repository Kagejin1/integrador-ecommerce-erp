from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MOCK_ORDERS_PATH = ROOT / "data" / "mock_orders.json"


def fetch_orders_from_ecommerce() -> list[dict[str, Any]]:
    if MOCK_ORDERS_PATH.exists():
        return json.loads(MOCK_ORDERS_PATH.read_text(encoding="utf-8"))

    return [
        {"ecommerce_order_id": "EC-1001", "customer_name": "Acme Spa", "total_amount": 120000},
        {"ecommerce_order_id": "EC-1002", "customer_name": "Retail Sur", "total_amount": 80000},
    ]


def send_order_to_erp(order_payload: dict[str, Any]) -> bool:
    _ = order_payload
    return True
