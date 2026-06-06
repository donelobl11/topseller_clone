from fastapi import APIRouter
from core.api.v1 import router as v1_router
from config import settings

router = APIRouter()
router.include_router(router=v1_router, prefix=settings.api_version_prefix)
