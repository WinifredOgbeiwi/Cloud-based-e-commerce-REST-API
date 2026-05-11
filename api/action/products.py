from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models.product import Product


def list_products(db: Session) -> list[Product]:
    return list(db.scalars(select(Product).order_by(Product.id)).all())


def get_product(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)


def create_product(
    db: Session,
    *,
    name: str,
    description: str | None,
    price_cents: int,
    created_by_admin_id: int,
) -> Product:
    product = Product(
        name=name,
        description=description,
        price_cents=price_cents,
        created_by_admin_id=created_by_admin_id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(
    db: Session,
    product: Product,
    *,
    name: str | None,
    description: str | None,
    price_cents: int | None,
) -> Product:
    if name is not None:
        product.name = name
    if description is not None:
        product.description = description
    if price_cents is not None:
        product.price_cents = price_cents
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()

