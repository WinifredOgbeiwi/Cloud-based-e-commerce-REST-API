from fastapi import FastAPI

from api.database.database import Base, engine as default_engine

import api.models.product  # noqa: F401
import api.models.customer  # noqa: F401
import api.models.order  # noqa: F401
from api.routes import auth_router, customers_router, orders_router, products_router


def create_api(*, engine_override=None) -> FastAPI:
    application = FastAPI(title="Glow-Up", version="1.0.0")
    Base.metadata.create_all(bind=engine_override or default_engine)
    application.include_router(auth_router)
    application.include_router(customers_router)
    application.include_router(products_router)
    application.include_router(orders_router)
    return application


api = create_api()
