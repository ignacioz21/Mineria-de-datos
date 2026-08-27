from fastapi import APIRouter

from app.db import repository

router = APIRouter()


@router.get("/estadisticas")
def obtener_estadisticas() -> dict:
    resultados = repository.obtener_resultados_topicos()
    if not resultados:
        return {
            "total_topicos": 0,
            "interes_promedio": 0.0,
            "continuidad_promedio": 0.0,
            "rechazo_promedio": 0.0,
            "confianza_promedio": 0.0,
            "topico_mas_relevante": None,
        }

    total = len(resultados)
    interes_promedio = sum(r["interes"] for r in resultados) / total
    continuidad_promedio = sum(r["continuidad"] for r in resultados) / total
    rechazo_promedio = sum(r["rechazo"] for r in resultados) / total
    confianza_promedio = sum(r.get("confianza", 0.0) for r in resultados) / total
    topico_mas_relevante = max(resultados, key=lambda r: r["interes"])["topico"]

    return {
        "total_topicos": total,
        "interes_promedio": interes_promedio,
        "continuidad_promedio": continuidad_promedio,
        "rechazo_promedio": rechazo_promedio,
        "confianza_promedio": confianza_promedio,
        "topico_mas_relevante": topico_mas_relevante,
    }
