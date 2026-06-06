from fastapi import APIRouter
from api.routes import router as v1_router
from config import settings

router = APIRouter()
router.include_router(router=v1_router, prefix="/v1")
