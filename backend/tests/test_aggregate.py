import pytest

from app.pipeline.aggregate import (
    UMBRAL_CONFIANZA,
    UMBRAL_INTERES,
    _calcular_scores,
    _extraer_evidencia,
    _extraer_mejoras,
    calcular_confianza,
)


def _mensaje(texto: str, sentimiento: str, timestamp_wa: str = "2026-01-01") -> dict:
    return {"texto": texto, "sentimiento": sentimiento, "timestamp_wa": timestamp_wa}


def test_calcular_scores_mayoria_positiva() -> None:
    mensajes = [
        _mensaje("bien", "positivo"),
        _mensaje("bien", "positivo"),
        _mensaje("mal", "negativo"),
    ]
    interes, continuidad, rechazo = _calcular_scores(mensajes, votos=[])
    assert continuidad == pytest.approx(2 / 3)
    assert rechazo == pytest.approx(1 / 3)
    assert interes == pytest.approx(len(mensajes) / UMBRAL_INTERES)


def test_calcular_scores_sin_datos() -> None:
    assert _calcular_scores([], []) == (0.0, 0.0, 0.0)


def test_calcular_confianza_satura_en_uno() -> None:
    mensajes = [_mensaje("x", "neutro") for _ in range(UMBRAL_CONFIANZA * 2)]
    assert calcular_confianza(mensajes) == 1.0


def test_extraer_mejoras_solo_negativos_con_marcador() -> None:
    mensajes = [
        _mensaje("deberian arreglar la plaza", "negativo"),
        _mensaje("todo bien por aca", "positivo"),
        _mensaje("es un asco pero no digo mas", "negativo"),
    ]
    mejoras = _extraer_mejoras(mensajes)
    assert len(mejoras) == 1
    assert mejoras[0].texto == "deberian arreglar la plaza"


def test_extraer_evidencia_respeta_limite() -> None:
    mensajes = [_mensaje(f"mensaje {i}", "neutro", timestamp_wa=f"2026-01-0{i}") for i in range(1, 8)]
    assert len(_extraer_evidencia(mensajes, limite=3)) == 3
