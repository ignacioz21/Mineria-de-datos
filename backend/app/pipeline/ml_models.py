"""Clasificación de tópico y sentimiento, ambas vía el LLM local (Ollama).

Los tópicos no son una lista fija predefinida: nacen de los datos reales —
del texto que escribe la gente, o del tópico que el creador de una encuesta
le asigna. Por eso `clasificar_topico` no matchea contra un catálogo cerrado:
le muestra al modelo los tópicos ya conocidos (ver
`repository.obtener_topicos_conocidos`) y le pide que encaje el mensaje en
uno existente, o proponga uno nuevo si no encaja en ninguno.

El sentimiento usa el léxico de lexicon.py como fallback determinístico si
Ollama no está disponible; el tópico no tiene un equivalente por reglas (no
tendría sentido matchear contra un catálogo fijo si el objetivo es evitarlo),
así que si Ollama falla el mensaje queda sin tópico (None) hasta la próxima
corrida del pipeline.
"""

import json
import logging

import httpx
import pandas as pd

from app.config import settings
from app.db import repository
from app.pipeline.etl import contar_coincidencias
from app.pipeline.lexicon import NEGATIVAS, POSITIVAS

logger = logging.getLogger(__name__)

SENTIMIENTOS_VALIDOS = {"positivo", "negativo", "neutro"}


def clasificar_topico(texto: str, topicos_existentes: list[str]) -> str | None:
    listado = ", ".join(topicos_existentes) if topicos_existentes else "(ninguno todavía)"
    prompt = (
        "Sos parte de un sistema que agrupa mensajes de una comunidad de WhatsApp por tópico.\n\n"
        f"Tópicos que ya existen: {listado}\n\n"
        f'Mensaje: "{texto}"\n\n'
        "Si el mensaje encaja claramente en uno de los tópicos existentes, respondé con ese "
        "nombre exacto. Si no encaja en ninguno pero tiene un tema identificable, proponé un "
        'nombre nuevo, corto, en snake_case y en español (ej: "estudio_biblico"). Si el mensaje '
        "no tiene ningún tema identificable (saludos, ruido, etc.), respondé null.\n\n"
        'Respondé ÚNICAMENTE con JSON válido de la forma: {"topico": "nombre_topico"} '
        'o {"topico": null}'
    )
    try:
        respuesta = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "format": "json",
            },
            timeout=30,
        )
        respuesta.raise_for_status()
        contenido = respuesta.json()["message"]["content"].strip()
        return json.loads(contenido)["topico"] or None
    except Exception:
        logger.exception("Fallo al clasificar tópico con Ollama, mensaje queda sin tópico.")
        return None


def _clasificar_sentimiento_reglas(texto_normalizado: str) -> str:
    positivas = contar_coincidencias(texto_normalizado, POSITIVAS)
    negativas = contar_coincidencias(texto_normalizado, NEGATIVAS)
    if positivas > negativas:
        return "positivo"
    if negativas > positivas:
        return "negativo"
    return "neutro"


def clasificar_sentimiento(texto: str, texto_normalizado: str) -> str:
    try:
        respuesta = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            "Clasificá el sentimiento del siguiente mensaje de una comunidad de "
                            'WhatsApp como "positivo", "negativo" o "neutro".\n\n'
                            f'Mensaje: "{texto}"\n\n'
                            "Respondé ÚNICAMENTE con JSON válido de la forma: "
                            '{"sentimiento": "positivo"}'
                        ),
                    }
                ],
                "stream": False,
                "format": "json",
            },
            timeout=30,
        )
        respuesta.raise_for_status()
        contenido = respuesta.json()["message"]["content"].strip()
        sentimiento = json.loads(contenido)["sentimiento"]
        if sentimiento in SENTIMIENTOS_VALIDOS:
            return sentimiento
    except Exception:
        logger.exception("Fallo al clasificar sentimiento con Ollama, uso reglas.")

    return _clasificar_sentimiento_reglas(texto_normalizado)


def clasificar_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    topicos_existentes = repository.obtener_topicos_conocidos()

    topicos_asignados = []
    for texto in df["texto"]:
        topico = clasificar_topico(texto, topicos_existentes)
        if topico and topico not in topicos_existentes:
            topicos_existentes.append(topico)
        topicos_asignados.append(topico)
    df["topico"] = topicos_asignados

    df["sentimiento"] = df.apply(
        lambda fila: clasificar_sentimiento(fila["texto"], fila["texto_normalizado"]), axis=1
    )
    return df
