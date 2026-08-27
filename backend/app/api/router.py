from fastapi import APIRouter

from app.api import encuestas, estadisticas, topicos
from app.pipeline.router import router as pipeline_router

router = APIRouter(tags=["api"])
router.include_router(topicos.router)
router.include_router(estadisticas.router)
router.include_router(encuestas.router)
router.include_router(pipeline_router)
