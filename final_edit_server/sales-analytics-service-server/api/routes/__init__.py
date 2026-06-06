from fastapi import APIRouter
from api.routes.auth import router as auth_router
from api.routes.stores import router as stores_router
from api.routes.ozon_api_routes import router as ozon_router
from api.routes.products_routes import router as products_router
from api.routes.orders_settings import router as orders_settings_router

router = APIRouter()

router.include_router(router=auth_router, prefix="/auth")
router.include_router(router=stores_router, prefix="/stores")
router.include_router(router=ozon_router, prefix="/ozon_api")
router.include_router(router=products_router, prefix="/products_routes")

router.include_router(router=orders_settings_router, prefix="/orders")