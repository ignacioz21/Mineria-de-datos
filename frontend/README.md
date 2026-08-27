# Frontend — Minería de Opiniones

Vite + React + TypeScript. Dashboard de estadísticas por tópico.

## Setup

```
npm install
cp .env.example .env
```

## Correr en dev

```
npm run dev
```

Requiere el backend corriendo (`uvicorn app.main:app --reload` en `../backend`) para que `src/api/client.ts` pueda consultar `/health`, `/topicos`, `/estadisticas`, `/encuestas`.
