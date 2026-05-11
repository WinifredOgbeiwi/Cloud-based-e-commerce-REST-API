from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.action.orders import list_orders_for_customer
from api.action.users import get_user_by_email, list_customers
from api.database.database import get_db
from api.models.customer import Customer
from api.schemas.customer import CustomerActionResponse, CustomerMeOut, CustomerPublic
from api.schemas.user import MessageOut
from api.security import get_current_user, get_password_hash, require_admin

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get(
    "",
    response_model=list[CustomerPublic],
    summary="List all customers (admin only)",
    description=(
        "Returns every registered customer (id, email, admin flag). "
        "**Requires an administrator Bearer token.** Normal users receive **403 Admin access required**."
    ),
)
def admin_list_customers(
    _: Annotated[Customer, Depends(require_admin)],
    db: Session = Depends(get_db),
) -> list[CustomerPublic]:
    return list_customers(db)


@router.get(
    "/me",
    response_model=CustomerMeOut,
    summary="Get logged-in customer's profile and orders",
    description=(
        "Looks up the customer tied to your JWT (`sub` = email), then returns that customer's "
        "**public fields** (never the password hash) plus **all orders** belonging to them. "
        "**Requires any valid customer Bearer token.** Non-admin customers only ever see themselves."
    ),
)
def read_me(
    db: Session = Depends(get_db),
    current_user: Customer = Depends(get_current_user),
) -> CustomerMeOut:
    orders = list_orders_for_customer(db, current_user.id)
    return CustomerMeOut(
        customer=current_user,
        orders=orders,
    )


@router.put(
    "/me",
    response_model=CustomerActionResponse,
    summary="Update logged-in customer's own account only",
    description=(
        "Updates **only** the row for the JWT-authenticated customer. Send JSON with `email` "
        "and/or `password` keys. Cannot change another user. **Requires Bearer token.**"
    ),
)
def update_me(
    payload: dict,
    db: Session = Depends(get_db),
    current_user: Customer = Depends(get_current_user),
) -> CustomerActionResponse:
    email = payload.get("email")
    password = payload.get("password")

    if email and email != current_user.email:
        existing = get_user_by_email(db, email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        current_user.email = email

    if password:
        current_user.hashed_password = get_password_hash(password)

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return CustomerActionResponse(message="Account updated successfully", customer=current_user)


@router.delete(
    "/{customer_id}",
    response_model=MessageOut,
    status_code=status.HTTP_200_OK,
    summary="Delete a customer by id (admin only)",
    description=(
        "**Administrators only.** Removes that customer's row permanently."
        " Normal tokens yield **403 Admin access required**."
    ),
)
def admin_delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_admin),
) -> MessageOut:
    customer = db.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(customer)
    db.commit()
    return MessageOut(message="Customer deleted successfully")


@router.put(
    "/{customer_id}",
    response_model=CustomerActionResponse,
    summary="Update any customer by id (admin only)",
    description=(
        "**Administrators only.** Body may include `email`, `password`, and/or `is_admin`. "
        "Normal users receive **403 Admin access required**."
    ),
)
def admin_update_customer(
    customer_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_admin),
) -> CustomerActionResponse:
    customer = db.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    email = payload.get("email")
    password = payload.get("password")
    is_admin = payload.get("is_admin")

    if email and email != customer.email:
        existing = get_user_by_email(db, email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        customer.email = email
    if password:
        customer.hashed_password = get_password_hash(password)
    if isinstance(is_admin, bool):
        customer.is_admin = is_admin

    db.add(customer)
    db.commit()
    db.refresh(customer)
    return CustomerActionResponse(message="Customer updated successfully", customer=customer)
