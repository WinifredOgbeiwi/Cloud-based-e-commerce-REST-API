from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=500)
    price_cents: int = Field(ge=1, le=10_000_000)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=500)
    price_cents: int | None = Field(default=None, ge=1, le=10_000_000)


class ProductOut(ProductBase):
    id: int
    created_by_admin_id: int

    model_config = {"from_attributes": True}


class ProductActionResponse(BaseModel):
    message: str
    product: ProductOut

