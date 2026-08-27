from fastapi import APIRouter

from app.db.client import get_database
from app.db.collections import ENCUESTAS

router = APIRouter()


@router.get("/encuestas")
def listar_encuestas() -> list[dict]:
    docs = get_database()[ENCUESTAS].find().sort("publicada_en", -1)
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]
