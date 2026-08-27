from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class Mensaje(BaseModel):
    wa_message_id: str
    wa_from: str
    tipo: str  # "texto" | "encuesta_respuesta"
    texto: str | None = None
    encuesta_id: str | None = None
    topico: str | None = None
    sentimiento: str | None = None
    timestamp_wa: datetime
    creado_en: datetime
    procesado: bool = False
    origen: Literal["simulador", "whatsapp"] = "whatsapp"
