"""Entrypoint del pipeline batch/cron: `python -m app.pipeline.run`."""

from app.db import repository
from app.pipeline import aggregate, etl, ml_models


def main() -> None:
    df = etl.extraer_mensajes_sin_procesar()
    if not df.empty:
        df = ml_models.clasificar_dataframe(df)
        actualizaciones = df[["_id", "topico", "sentimiento"]].to_dict("records")
        repository.actualizar_clasificaciones_bulk(actualizaciones)
        print(f"Clasificados {len(actualizaciones)} mensajes.")
    else:
        print("No hay mensajes sin procesar.")

    aggregate.actualizar_resultados()
    print("Resultados por tópico actualizados.")


if __name__ == "__main__":
    main()
