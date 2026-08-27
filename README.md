# Minería de Opiniones

Bot de WhatsApp (Meta Business Cloud API) + MongoDB + pipeline ML (scikit-learn/pandas/numpy) para medir qué temas le importan a una comunidad, qué seguir construyendo, qué no gusta y qué se podría mejorar. Ver `design/arquitectura-v1.0.svg` para la arquitectura completa.

## Estructura

- `backend/` — FastAPI (bot/webhook + API REST) + pipeline ML batch. Ver `backend/README.md`.
- `frontend/` — Dashboard React (Vite + TS). Ver `frontend/README.md`.
- `design/` — mockups de arquitectura.

## Levantar todo en local

1. `docker compose up -d` — levanta MongoDB en `localhost:27017`.
2. Backend: `cd backend`, seguir `backend/README.md`.
3. Frontend: `cd frontend`, seguir `frontend/README.md`.

## Estado

Scaffold inicial (estructura + esqueleto que arranca, sin lógica de negocio real todavía). Ver el plan en `.claude/plans` de la sesión que lo generó para el detalle de qué falta implementar.
