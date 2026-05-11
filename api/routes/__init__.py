from api.routes.auth import router as auth_router
from api.routes.customers import router as customers_router
from api.routes.orders import router as orders_router
from api.routes.products import router as products_router

__all__ = ["auth_router", "customers_router", "products_router", "orders_router"]
