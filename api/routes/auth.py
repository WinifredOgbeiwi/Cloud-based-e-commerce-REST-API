from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.action.users import authenticate_user, create_user, get_user_by_email
from api.database.database import get_db
from api.schemas.customer import CustomerActionResponse, CustomerCreate, CustomerLogin, CustomerPublic
from api.schemas.user import TokenActionResponse
from api.security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=CustomerActionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer account",
    description="Creates a non-admin customer. No Bearer token needed. Fails with **400** if the email exists.",
)
def register(payload: CustomerCreate, db: Session = Depends(get_db)) -> CustomerActionResponse:
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    customer = create_user(db, email=payload.email, password=payload.password)
    return CustomerActionResponse(message="Registration successful", customer=customer)


@router.post(
    "/login",
    response_model=TokenActionResponse,
    summary="Login and get JWT",
    description="Returns a **Bearer** `access_token` (JWT `sub` = your email). Use it in Swagger **Authorize**.",
)
def login(payload: CustomerLogin, db: Session = Depends(get_db)) -> TokenActionResponse:
    customer = authenticate_user(db, email=payload.email, password=payload.password)
    if not customer:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    token = create_access_token(subject=customer.email)
    return TokenActionResponse(message="Login successful", access_token=token, token_type="bearer")
