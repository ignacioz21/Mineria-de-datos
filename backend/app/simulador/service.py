import uuid
from datetime import datetime, timezone
from typing import Literal

from app.db import repository
from app.models.encuesta import Encuesta
from app.models.mensaje import Mensaje
from app.models.voto_reaccion import VotoReaccion


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def crear_mensaje_simulado(usuario: str, texto: str, encuesta_id: str | None = None) -> Mensaje:
    ahora = _ahora()
    mensaje = Mensaje(
        wa_message_id=f"sim-{uuid.uuid4()}",
        wa_from=usuario,
        tipo="encuesta_respuesta" if encuesta_id else "texto",
        texto=texto,
        encuesta_id=encuesta_id,
        timestamp_wa=ahora,
        creado_en=ahora,
        origen="simulador",
    )
    repository.guardar_mensaje(mensaje)
    return mensaje


def crear_encuesta_simulada(
    pregunta: str,
    opciones: list[str],
    origen: Literal["simulador", "whatsapp"] = "simulador",
    topico: str | None = None,
) -> Encuesta:
    encuesta = Encuesta(
        wa_poll_id=f"sim-{uuid.uuid4()}",
        pregunta=pregunta,
        opciones=opciones,
        topico=topico,
        publicada_en=_ahora(),
        origen=origen,
    )
    repository.guardar_encuesta(encuesta)
    return encuesta


def crear_voto_simulado(
    usuario: str,
    tipo: str,
    valor: str,
    encuesta_id: str | None = None,
    mensaje_id: str | None = None,
) -> VotoReaccion:
    ahora = _ahora()
    voto = VotoReaccion(
        encuesta_id=encuesta_id,
        mensaje_id=mensaje_id,
        wa_from=usuario,
        tipo=tipo,
        valor=valor,
        timestamp_wa=ahora,
        creado_en=ahora,
        origen="simulador",
    )
    repository.guardar_voto(voto)
    return voto
