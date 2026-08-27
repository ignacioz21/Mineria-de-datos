from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class Encuesta(BaseModel):
    wa_poll_id: str
    pregunta: str
    opciones: list[str]
    topico: str | None = None
    publicada_en: datetime
    estado: str = "activa"  # "activa" | "cerrada"
    origen: Literal["simulador", "whatsapp"] = "whatsapp"
