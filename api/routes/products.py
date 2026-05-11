from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.action.products import create_product, delete_product, get_product, list_products, update_product
from api.database.database import get_db
from api.schemas.product import ProductActionResponse, ProductCreate, ProductOut, ProductUpdate
from api.schemas.user import MessageOut
from api.models.customer import Customer
from api.security import require_admin

router = APIRouter(prefix="/products", tags=["products"])


@router.get(
    "",
    response_model=list[ProductOut],
    summary="List all products",
    description="Public catalogue. No authentication required.",
)
def read_products(db: Session = Depends(get_db)) -> list[ProductOut]:
    return list_products(db)


@router.get(
    "/{product_id}",
    response_model=ProductOut,
    summary="Get one product by id",
    description="Returns a single row from the catalogue. No authentication required.",
)
def read_product(product_id: int, db: Session = Depends(get_db)) -> ProductOut:
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post(
    "",
    response_model=ProductActionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create product (admin only)",
    description=(
        "**Administrator Bearer token required.** Records `created_by_admin_id` from your account. "
        "Non-admins receive **403 Admin access required**."
    ),
)
def create_product_route(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_admin),
) -> ProductActionResponse:
    product = create_product(
        db,
        name=payload.name,
        description=payload.description,
        price_cents=payload.price_cents,
        created_by_admin_id=admin.id,
    )
    return ProductActionResponse(message="Product created successfully", product=product)


@router.put(
    "/{product_id}",
    response_model=ProductActionResponse,
    summary="Update product (admin only)",
    description="**Administrator only.** Non-admins receive **403 Admin access required**.",
)
def update_product_route(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_admin),
) -> ProductActionResponse:
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product = update_product(
        db,
        product,
        name=payload.name,
        description=payload.description,
        price_cents=payload.price_cents,
    )
    return ProductActionResponse(message="Product updated successfully", product=product)


@router.delete(
    "/{product_id}",
    response_model=MessageOut,
    status_code=status.HTTP_200_OK,
    summary="Delete product (admin only)",
    description="**Administrator only.** Non-admins receive **403 Admin access required**.",
)
def delete_product_route(
    product_id: int,
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_admin),
) -> MessageOut:
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    delete_product(db, product)
    return MessageOut(message="Product deleted successfully")

