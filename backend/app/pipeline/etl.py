"""ETL/limpieza (pandas, numpy): lee `mensajes` sin procesar y arma el dataset
de entrada para app.pipeline.ml_models.
"""

import unicodedata

import pandas as pd

from app.db import repository


def contar_coincidencias(texto_normalizado: str, terminos: list[str] | set[str]) -> int:
    """Cuenta términos (de una o varias palabras) presentes como palabra(s)
    completas en el texto, evitando falsos positivos de substring (ej. "mal"
    dentro de "animal")."""
    texto_pad = f" {texto_normalizado} "
    return sum(1 for termino in terminos if f" {termino} " in texto_pad)


def normalizar_texto(texto: str) -> str:
    """Minúsculas, sin acentos, sin puntuación."""
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = "".join(c if c.isalnum() or c.isspace() else " " for c in texto)
    return " ".join(texto.split())


def extraer_mensajes_sin_procesar() -> pd.DataFrame:
    mensajes = repository.obtener_mensajes_sin_procesar()
    df = pd.DataFrame(mensajes)
    if df.empty:
        return pd.DataFrame(columns=["_id", "texto", "texto_normalizado", "wa_from", "timestamp_wa", "encuesta_id"])
    df["texto_normalizado"] = df["texto"].apply(normalizar_texto)
    return df
