from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.action.orders import create_order, get_order_for_customer, list_orders_for_customer
from api.action.products import get_product
from api.database.database import get_db
from api.models.customer import Customer
from api.schemas.order import OrderActionResponse, OrderCreate, OrderOut
from api.security import get_current_user

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get(
    "",
    response_model=list[OrderOut],
    summary="List my orders",
    description="**Bearer required.** Returns only orders for the JWT-authenticated customer.",
)
def read_orders(
    db: Session = Depends(get_db),
    current_user: Customer = Depends(get_current_user),
) -> list[OrderOut]:
    return list_orders_for_customer(db, current_user.id)


@router.get(
    "/{order_id}",
    response_model=OrderOut,
    summary="Get one order (must be mine)",
    description="**Bearer required.** Returns **404** if the order id does not exist or belongs to another customer.",
)
def read_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: Customer = Depends(get_current_user),
) -> OrderOut:
    order = get_order_for_customer(db, order_id, current_user.id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post(
    "",
    response_model=OrderActionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Place an order",
    description=(
        "**Bearer required.** Computes `total_price_cents` from the product catalogue. "
        "Fails with **400** if `product_id` is invalid."
    ),
)
def create_order_route(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    current_user: Customer = Depends(get_current_user),
) -> OrderActionResponse:
    product = get_product(db, payload.product_id)
    if not product:
        raise HTTPException(status_code=400, detail="Invalid product_id")
    total = product.price_cents * payload.quantity
    order = create_order(
        db,
        customer_id=current_user.id,
        product_id=payload.product_id,
        quantity=payload.quantity,
        total_price_cents=total,
    )
    return OrderActionResponse(message="Order created successfully", order=order)

