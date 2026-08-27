from app.pipeline.priorizador import elegir_siguiente_topico

TOPICOS = ["topico_a", "topico_b", "topico_c"]


def _resultado(confianza: float, ambiguedad: float) -> dict:
    return {"confianza": confianza, "ambiguedad": ambiguedad}


def test_elige_topico_con_menos_confianza_y_mas_ambiguedad() -> None:
    resultados = {t: _resultado(confianza=0.9, ambiguedad=0.1) for t in TOPICOS}
    objetivo = TOPICOS[0]
    resultados[objetivo] = _resultado(confianza=0.1, ambiguedad=0.9)
    encuestas_por_topico = {t: [] for t in TOPICOS}

    eleccion = elegir_siguiente_topico(
        resultados=resultados, encuestas_por_topico=encuestas_por_topico, topicos=TOPICOS
    )

    assert eleccion["topico"] == objetivo


def test_topico_sin_resultado_previo_tiene_prioridad_alta() -> None:
    resultados = {t: _resultado(confianza=0.8, ambiguedad=0.2) for t in TOPICOS}
    resultados[TOPICOS[-1]] = None
    encuestas_por_topico = {t: [] for t in TOPICOS}

    eleccion = elegir_siguiente_topico(
        resultados=resultados, encuestas_por_topico=encuestas_por_topico, topicos=TOPICOS
    )

    assert eleccion["topico"] == TOPICOS[-1]


def test_sin_topicos_devuelve_none() -> None:
    assert elegir_siguiente_topico(resultados={}, encuestas_por_topico={}, topicos=[]) is None
