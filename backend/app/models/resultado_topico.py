from datetime import datetime

from pydantic import BaseModel


class MejoraSugerida(BaseModel):
    texto: str
    score: float


class ResultadoTopico(BaseModel):
    topico: str
    actualizado_en: datetime
    interes: float
    continuidad: float
    rechazo: float
    confianza: float = 0.0
    ambiguedad: float = 0.0
    mejoras_sugeridas: list[MejoraSugerida] = []
    evidencia: list[str] = []
