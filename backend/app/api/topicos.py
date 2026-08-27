from fastapi import APIRouter

from app.db import repository

router = APIRouter()


@router.get("/topicos")
def listar_topicos() -> list[dict]:
    return repository.obtener_resultados_topicos()
