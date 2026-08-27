# Backend — Minería de Opiniones

FastAPI + PyMongo + pipeline ML (scikit-learn/pandas/numpy).

## Setup

```
pip install -r requirements.txt
cp .env.example .env
```

## Correr la API (bot webhook + REST)

```
uvicorn app.main:app --reload
```

- `GET /health` — healthcheck
- `GET /webhook`, `POST /webhook` — bot/ingesta (Meta WhatsApp Cloud API)
- `GET /topicos`, `GET /estadisticas`, `GET /encuestas` — API REST

## Correr el pipeline ML (batch/cron)

```
python -m app.pipeline.run
```

## Tests

```
pytest
```
