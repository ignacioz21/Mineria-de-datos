from bson import ObjectId
from pymongo import UpdateOne

from app.db.client import get_database
from app.db.collections import ENCUESTAS, MENSAJES, RESULTADOS_TOPICOS, VOTOS_REACCIONES
from app.models.encuesta import Encuesta
from app.models.mensaje import Mensaje
from app.models.resultado_topico import ResultadoTopico
from app.models.voto_reaccion import VotoReaccion


def guardar_mensaje(mensaje: Mensaje) -> str:
    result = get_database()[MENSAJES].insert_one(mensaje.model_dump())
    return str(result.inserted_id)


def guardar_encuesta(encuesta: Encuesta) -> str:
    result = get_database()[ENCUESTAS].insert_one(encuesta.model_dump())
    return str(result.inserted_id)


def guardar_voto(voto: VotoReaccion) -> str:
    result = get_database()[VOTOS_REACCIONES].insert_one(voto.model_dump())
    return str(result.inserted_id)


def obtener_mensajes_sin_procesar() -> list[dict]:
    docs = get_database()[MENSAJES].find({"procesado": False, "texto": {"$ne": None}})
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]


def actualizar_clasificaciones_bulk(actualizaciones: list[dict]) -> int:
    """actualizaciones: lista de {"_id": str, "topico": str | None, "sentimiento": str}."""
    if not actualizaciones:
        return 0
    operaciones = [
        UpdateOne(
            {"_id": ObjectId(item["_id"])},
            {"$set": {"topico": item["topico"], "sentimiento": item["sentimiento"], "procesado": True}},
        )
        for item in actualizaciones
    ]
    result = get_database()[MENSAJES].bulk_write(operaciones)
    return result.modified_count


def obtener_mensajes_por_topico(topico: str) -> list[dict]:
    docs = get_database()[MENSAJES].find({"procesado": True, "topico": topico})
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]


def obtener_encuestas_por_topico(topico: str | None = None, limite: int = 5) -> list[dict]:
    filtro = {"topico": topico} if topico else {}
    docs = get_database()[ENCUESTAS].find(filtro).sort("publicada_en", -1).limit(limite)
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]


def obtener_votos_por_encuesta_ids(encuesta_ids: list[str]) -> list[dict]:
    if not encuesta_ids:
        return []
    docs = get_database()[VOTOS_REACCIONES].find({"encuesta_id": {"$in": encuesta_ids}})
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]


def upsert_resultado_topico(resultado: ResultadoTopico) -> None:
    get_database()[RESULTADOS_TOPICOS].update_one(
        {"topico": resultado.topico},
        {"$set": resultado.model_dump()},
        upsert=True,
    )


def obtener_resultados_topicos() -> list[dict]:
    docs = get_database()[RESULTADOS_TOPICOS].find().sort("actualizado_en", -1)
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]


def obtener_resultado_topico(topico: str) -> dict | None:
    doc = get_database()[RESULTADOS_TOPICOS].find_one({"topico": topico})
    return {**doc, "_id": str(doc["_id"])} if doc else None


def obtener_topicos_conocidos() -> list[str]:
    """Tópicos "conocidos" no son una lista fija: nacen de los mensajes ya
    clasificados y de las encuestas publicadas (el creador de una encuesta le
    puede asignar un tópico directamente)."""
    db = get_database()
    de_mensajes = db[MENSAJES].distinct("topico", {"topico": {"$ne": None}})
    de_encuestas = db[ENCUESTAS].distinct("topico", {"topico": {"$ne": None}})
    return sorted(set(de_mensajes) | set(de_encuestas))


def eliminar_resultados_topicos_obsoletos(topicos_vigentes: list[str]) -> None:
    get_database()[RESULTADOS_TOPICOS].delete_many({"topico": {"$nin": topicos_vigentes}})
