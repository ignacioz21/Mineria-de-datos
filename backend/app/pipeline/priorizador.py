"""Prioriza qué tópico necesita más datos de la comunidad (ciclo tipo active
learning): baja confianza, alta ambigüedad y mucho tiempo sin preguntarse
suman prioridad para la próxima encuesta.
"""

from datetime import datetime, timezone

from app.db import repository

PESO_CONFIANZA = 0.5
PESO_AMBIGUEDAD = 0.3
PESO_RECENCIA = 0.2
DIAS_RECENCIA_MAXIMA = 30


def _dias_desde_ultima_encuesta(encuestas_topico: list[dict]) -> float:
    if not encuestas_topico:
        return DIAS_RECENCIA_MAXIMA
    ultima = max(e["publicada_en"] for e in encuestas_topico)
    if ultima.tzinfo is None:
        ultima = ultima.replace(tzinfo=timezone.utc)
    dias = (datetime.now(timezone.utc) - ultima).days
    return min(dias, DIAS_RECENCIA_MAXIMA)


def _justificar(confianza: float, ambiguedad: float, recencia: float) -> str:
    razones = []
    if confianza < 0.3:
        razones.append("poca evidencia todavía")
    if ambiguedad > 0.6:
        razones.append("opiniones muy divididas")
    if recencia > 0.6:
        razones.append("hace tiempo que no se pregunta sobre esto")
    if not razones:
        razones.append("mantiene el tópico bajo seguimiento")
    return ", ".join(razones)


def _puntuar_topico(topico: str, resultado: dict | None, encuestas_topico: list[dict]) -> dict:
    confianza = resultado.get("confianza", 0.0) if resultado else 0.0
    ambiguedad = resultado.get("ambiguedad", 1.0) if resultado else 1.0
    recencia = _dias_desde_ultima_encuesta(encuestas_topico) / DIAS_RECENCIA_MAXIMA
    score = (1 - confianza) * PESO_CONFIANZA + ambiguedad * PESO_AMBIGUEDAD + recencia * PESO_RECENCIA
    return {
        "topico": topico,
        "score": score,
        "confianza": confianza,
        "ambiguedad": ambiguedad,
        "justificacion": _justificar(confianza, ambiguedad, recencia),
    }


def elegir_siguiente_topico(
    resultados: dict[str, dict | None] | None = None,
    encuestas_por_topico: dict[str, list[dict]] | None = None,
    topicos: list[str] | None = None,
) -> dict | None:
    """Si no se inyectan datos (uso normal vía API), se traen de Mongo.
    Devuelve None si todavía no nació ningún tópico (sin mensajes clasificados
    ni encuestas con tópico asignado)."""
    if topicos is None:
        topicos = repository.obtener_topicos_conocidos()
    if not topicos:
        return None
    if resultados is None:
        resultados = {t: repository.obtener_resultado_topico(t) for t in topicos}
    if encuestas_por_topico is None:
        encuestas_por_topico = {t: repository.obtener_encuestas_por_topico(t, limite=1) for t in topicos}

    puntuados = [
        _puntuar_topico(t, resultados.get(t), encuestas_por_topico.get(t, []))
        for t in topicos
    ]
    return max(puntuados, key=lambda p: p["score"])
