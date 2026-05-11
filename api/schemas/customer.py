from pydantic import BaseModel, EmailStr, Field


class CustomerCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class CustomerLogin(BaseModel):
    email: EmailStr
    password: str


class CustomerPublic(BaseModel):
    id: int
    email: EmailStr
    is_admin: bool

    model_config = {"from_attributes": True}


class CustomerActionResponse(BaseModel):
    message: str
    customer: CustomerPublic


class CustomerMeOut(BaseModel):
    customer: CustomerPublic
    orders: list["OrderOut"]


from api.schemas.order import OrderOut  # noqa: E402

