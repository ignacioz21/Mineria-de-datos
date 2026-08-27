import pytest

from app.pipeline.etl import normalizar_texto
from app.pipeline.ml_models import _clasificar_sentimiento_reglas

# clasificar_topico ya no tiene un camino determinístico por reglas (el
# tópico lo decide el LLM local, encajándolo en tópicos existentes o
# proponiendo uno nuevo) — no se testea acá por lo mismo que
# generador_encuestas: depende de un servicio externo (Ollama) corriendo.


@pytest.mark.parametrize(
    ("texto", "sentimiento_esperado"),
    [
        ("gracias, esta muy bien y es util", "positivo"),
        ("es un problema, esta muy mal y no funciona", "negativo"),
        ("el colectivo pasa a las 8", "neutro"),
    ],
)
def test_clasificar_sentimiento_reglas(texto: str, sentimiento_esperado: str) -> None:
    # Cubre el fallback determinístico (sin Ollama) de clasificar_sentimiento;
    # el camino que llama al LLM no se testea acá porque depende de un
    # servicio externo corriendo, igual que generador_encuestas.
    assert _clasificar_sentimiento_reglas(normalizar_texto(texto)) == sentimiento_esperado
