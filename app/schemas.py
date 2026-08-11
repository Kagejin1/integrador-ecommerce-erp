from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class OrderBase(BaseModel):
    ecommerce_order_id: str
    customer_name: str
    total_amount: int


class OrderResponse(OrderBase):
    id: int
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
