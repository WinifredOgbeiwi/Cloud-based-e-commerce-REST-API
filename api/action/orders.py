from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from api.models.order import Order


def list_orders_for_customer(db: Session, customer_id: int) -> list[Order]:
    stmt = (
        select(Order)
        .where(Order.customer_id == customer_id)
        .options(selectinload(Order.product))
        .order_by(Order.id)
    )
    return list(db.scalars(stmt).all())


def get_order_for_customer(db: Session, order_id: int, customer_id: int) -> Order | None:
    stmt = (
        select(Order)
        .where(Order.id == order_id, Order.customer_id == customer_id)
        .options(selectinload(Order.product))
    )
    return db.scalar(stmt)


def create_order(
    db: Session,
    *,
    customer_id: int,
    product_id: int,
    quantity: int,
    total_price_cents: int,
) -> Order:
    order = Order(
        customer_id=customer_id,
        product_id=product_id,
        quantity=quantity,
        total_price_cents=total_price_cents,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

