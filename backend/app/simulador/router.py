from pydantic import BaseModel

from fastapi import APIRouter

from app.db.client import get_database
from app.db.collections import MENSAJES
from app.simulador import service

router = APIRouter(prefix="/simulador", tags=["simulador"])


class MensajeSimuladoIn(BaseModel):
    usuario: str
    texto: str
    encuesta_id: str | None = None


class EncuestaSimuladaIn(BaseModel):
    pregunta: str
    opciones: list[str]
    topico: str | None = None


class VotoSimuladoIn(BaseModel):
    usuario: str
    tipo: str  # "voto" | "reaccion"
    valor: str
    encuesta_id: str | None = None
    mensaje_id: str | None = None


@router.post("/mensajes", status_code=201)
def crear_mensaje(body: MensajeSimuladoIn) -> dict:
    mensaje = service.crear_mensaje_simulado(body.usuario, body.texto, body.encuesta_id)
    return mensaje.model_dump()


@router.get("/mensajes")
def listar_mensajes() -> list[dict]:
    docs = get_database()[MENSAJES].find().sort("creado_en", -1)
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]


@router.post("/encuestas", status_code=201)
def crear_encuesta(body: EncuestaSimuladaIn) -> dict:
    encuesta = service.crear_encuesta_simulada(body.pregunta, body.opciones, topico=body.topico)
    return encuesta.model_dump()


@router.post("/votos", status_code=201)
def crear_voto(body: VotoSimuladoIn) -> dict:
    voto = service.crear_voto_simulado(
        body.usuario, body.tipo, body.valor, body.encuesta_id, body.mensaje_id
    )
    return voto.model_dump()
