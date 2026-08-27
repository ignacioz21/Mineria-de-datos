from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class VotoReaccion(BaseModel):
    encuesta_id: str | None = None
    mensaje_id: str | None = None
    wa_from: str
    tipo: str  # "voto" | "reaccion"
    valor: str
    timestamp_wa: datetime
    creado_en: datetime
    origen: Literal["simulador", "whatsapp"] = "whatsapp"
