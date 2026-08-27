"""Léxico de sentimiento en español (positivo/negativo) y marcadores de
sugerencia, curados a mano. Sin dependencias externas ni llamadas de red.
"""

POSITIVAS: set[str] = {
    "bueno",
    "buena",
    "excelente",
    "genial",
    "gracias",
    "bien",
    "util",
    "mejora",
    "mejoro",
    "apoyo",
    "interesante",
    "sirve",
    "recomendable",
    "contento",
    "contenta",
    "logro",
    "recomiendo",
    "bendicion",
    "bendecido",
    "bendecida",
}

NEGATIVAS: set[str] = {
    "malo",
    "mala",
    "pesimo",
    "pesima",
    "horrible",
    "problema",
    "queja",
    "falta",
    "nunca",
    "mal",
    "peor",
    "molesto",
    "molesta",
    "inseguro",
    "insegura",
    "rechazo",
    "no sirve",
    "no funciona",
    "conflicto",
    "division",
}

MARCADORES_SUGERENCIA: list[str] = [
    "deberian",
    "deberia",
    "falta",
    "seria mejor",
    "seria bueno",
    "podrian",
    "hace falta",
    "sugiero",
    "propongo",
    "ojala",
]
