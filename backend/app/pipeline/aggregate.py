"""Construye y escribe los documentos `resultados_topicos` (interés,
continuidad, rechazo, confianza, ambigüedad, mejoras_sugeridas, evidencia) en
MongoDB, a partir de los mensajes ya clasificados y los votos/reacciones de
las encuestas de cada tópico.
"""

from datetime import datetime, timezone

from app.db import repository
from app.models.resultado_topico import MejoraSugerida, ResultadoTopico
from app.pipeline.etl import contar_coincidencias, normalizar_texto
from app.pipeline.lexicon import MARCADORES_SUGERENCIA

UMBRAL_INTERES = 30
UMBRAL_CONFIANZA = 20


def _calcular_scores(mensajes: list[dict], votos: list[dict]) -> tuple[float, float, float]:
    interes = min(1.0, (len(mensajes) + len(votos)) / UMBRAL_INTERES)
    positivas = sum(1 for m in mensajes if m.get("sentimiento") == "positivo")
    negativas = sum(1 for m in mensajes if m.get("sentimiento") == "negativo")
    total_polar = positivas + negativas
    continuidad = positivas / total_polar if total_polar else 0.0
    rechazo = negativas / total_polar if total_polar else 0.0
    return interes, continuidad, rechazo


def _extraer_mejoras(mensajes: list[dict], limite: int = 5) -> list[MejoraSugerida]:
    mejoras = []
    for mensaje in mensajes:
        if mensaje.get("sentimiento") != "negativo":
            continue
        texto = mensaje.get("texto") or ""
        texto_normalizado = normalizar_texto(texto)
        coincidencias = contar_coincidencias(texto_normalizado, MARCADORES_SUGERENCIA)
        if coincidencias > 0:
            mejoras.append(MejoraSugerida(texto=texto, score=float(coincidencias)))
    mejoras.sort(key=lambda m: m.score, reverse=True)
    return mejoras[:limite]


def _extraer_evidencia(mensajes: list[dict], limite: int = 5) -> list[str]:
    ordenados = sorted(mensajes, key=lambda m: m.get("timestamp_wa") or "", reverse=True)
    return [m["texto"] for m in ordenados if m.get("texto")][:limite]


def calcular_confianza(mensajes: list[dict]) -> float:
    return min(1.0, len(mensajes) / UMBRAL_CONFIANZA)


def construir_resultado_topico(topico: str, mensajes: list[dict], votos: list[dict]) -> ResultadoTopico:
    interes, continuidad, rechazo = _calcular_scores(mensajes, votos)
    return ResultadoTopico(
        topico=topico,
        actualizado_en=datetime.now(timezone.utc),
        interes=interes,
        continuidad=continuidad,
        rechazo=rechazo,
        confianza=calcular_confianza(mensajes),
        ambiguedad=1 - abs(continuidad - rechazo),
        mejoras_sugeridas=_extraer_mejoras(mensajes),
        evidencia=_extraer_evidencia(mensajes),
    )


def actualizar_resultados() -> None:
    topicos_conocidos = repository.obtener_topicos_conocidos()
    for topico in topicos_conocidos:
        mensajes = repository.obtener_mensajes_por_topico(topico)
        encuestas = repository.obtener_encuestas_por_topico(topico, limite=1000)
        encuesta_ids = [e["wa_poll_id"] for e in encuestas]
        votos = repository.obtener_votos_por_encuesta_ids(encuesta_ids)
        resultado = construir_resultado_topico(topico, mensajes, votos)
        repository.upsert_resultado_topico(resultado)
    repository.eliminar_resultados_topicos_obsoletos(topicos_conocidos)
