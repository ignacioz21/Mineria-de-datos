from fastapi import APIRouter
from pydantic import BaseModel

from app.pipeline import generador_encuestas, priorizador
from app.simulador import service

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


class ConfirmarEncuestaIn(BaseModel):
    pregunta: str
    opciones: list[str]
    topico: str


@router.get("/proxima-encuesta")
def proxima_encuesta() -> dict:
    eleccion = priorizador.elegir_siguiente_topico()
    if eleccion is None:
        return {
            "topico": None,
            "pregunta": None,
            "opciones": [],
            "justificacion": (
                "Todavía no hay tópicos: mandá algún mensaje o publicá una encuesta con un "
                "tópico asignado primero."
            ),
        }
    sugerencia = generador_encuestas.generar_encuesta(eleccion["topico"])
    return {**sugerencia, **eleccion}


@router.post("/confirmar-encuesta", status_code=201)
def confirmar_encuesta(body: ConfirmarEncuestaIn) -> dict:
    encuesta = service.crear_encuesta_simulada(
        body.pregunta, body.opciones, origen="whatsapp", topico=body.topico
    )
    return encuesta.model_dump()
