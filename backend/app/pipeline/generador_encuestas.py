"""Genera la próxima encuesta (pregunta + opciones) para el tópico priorizado.
Redactar lenguaje natural coherente no es algo que reglas/keywords puedan
hacer bien, así que este es el único punto del pipeline que llama a un LLM
— corriendo localmente vía Ollama (sin depender de una API paga externa) —
y solo on-demand, nunca desde el batch/cron. Si Ollama no está corriendo, el
modelo no está descargado, o falla la llamada, cae a una pregunta plantilla
genérica para no romper el flujo.
"""

import json
import logging

import httpx

from app.config import settings
from app.db import repository

logger = logging.getLogger(__name__)


def _construir_prompt(topico: str, resultado: dict | None, encuestas_previas: list[str]) -> str:
    evidencia_items = (resultado.get("evidencia") if resultado else []) or []
    mejoras_items = (resultado.get("mejoras_sugeridas") if resultado else []) or []
    evidencia = "\n".join(f"- {e}" for e in evidencia_items) or "(sin mensajes todavía)"
    mejoras = "\n".join(f"- {m['texto']}" for m in mejoras_items) or "(ninguna todavía)"
    previas = "\n".join(f"- {p}" for p in encuestas_previas) or "(ninguna todavía)"
    return f"""Sos parte de un sistema que ayuda a una comunidad de WhatsApp a priorizar qué mejorar. El tópico que más necesita más datos ahora es "{topico}".

Mensajes de evidencia recientes sobre este tópico:
{evidencia}

Sugerencias de mejora detectadas:
{mejoras}

Preguntas ya hechas sobre este tópico (no las repitas):
{previas}

Redactá UNA encuesta corta en español, clara y neutral, para publicar en el grupo de WhatsApp de la comunidad, que ayude a entender mejor la opinión sobre "{topico}". Respondé ÚNICAMENTE con JSON válido de la forma:
{{"pregunta": "...", "opciones": ["...", "...", "..."]}}
Entre 2 y 4 opciones cortas."""


def _pregunta_plantilla(topico: str) -> dict:
    return {
        "pregunta": f"¿Qué tan importante es para vos el tema de {topico.replace('_', ' ')} hoy?",
        "opciones": ["Muy importante", "Algo importante", "Poco importante", "Nada importante"],
    }


def generar_encuesta(topico: str) -> dict:
    resultado = repository.obtener_resultado_topico(topico)
    encuestas_previas = [e["pregunta"] for e in repository.obtener_encuestas_por_topico(topico, limite=5)]

    try:
        respuesta = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": [
                    {"role": "user", "content": _construir_prompt(topico, resultado, encuestas_previas)}
                ],
                "stream": False,
                "format": "json",
            },
            timeout=60,
        )
        respuesta.raise_for_status()
        contenido = respuesta.json()["message"]["content"].strip()
        sugerencia = json.loads(contenido)
        if "pregunta" in sugerencia and "opciones" in sugerencia:
            return sugerencia
    except Exception:
        logger.exception("Fallo al generar encuesta con Ollama para el tópico %s, uso plantilla.", topico)

    return _pregunta_plantilla(topico)
