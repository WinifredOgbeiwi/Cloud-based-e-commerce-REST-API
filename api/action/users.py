from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models.customer import Customer
from api.security import get_password_hash, verify_password


def get_user_by_email(db: Session, email: str) -> Customer | None:
    return db.scalar(select(Customer).where(Customer.email == email))


def list_customers(db: Session) -> list[Customer]:
    return list(db.scalars(select(Customer).order_by(Customer.id)).all())


def create_user(db: Session, email: str, password: str) -> Customer:
    customer = Customer(email=email, hashed_password=get_password_hash(password))
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def authenticate_user(db: Session, email: str, password: str) -> Customer | None:
    customer = get_user_by_email(db, email)
    if not customer:
        return None
    if not verify_password(password, customer.hashed_password):
        return None
    return customer

