from datetime import datetime

from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    product_id: int = Field(ge=1)
    quantity: int = Field(ge=1, le=100)


class OrderProductSummary(BaseModel):
    """Minimal product snapshot embedded on order responses."""

    id: int
    name: str
    price_cents: int

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    customer_id: int
    quantity: int
    total_price_cents: int
    created_at: datetime
    product: OrderProductSummary

    model_config = {"from_attributes": True}


class OrderActionResponse(BaseModel):
    message: str
    order: OrderOut

