---
name: run-mineriaopiniones
description: Build, run, and drive Minería de Opiniones (Mongo + FastAPI backend + React dashboard). Use when asked to start the app, run the backend/frontend, hit the API, exercise the /simulador flow, screenshot the dashboard, or run tests.
---

> **Draft, not yet live-verified.** This skill was authored by reading the
> code (`backend/app/**`, `frontend/src/**`, `docker-compose.yml`,
> `pytest.ini`) rather than by executing the commands in this session —
> the run was skipped at the user's request. Treat every command below as
> a strong first draft: run `smoke.sh` once before trusting it blindly,
> and update this note (and the rest of the file) once it's been
> exercised end-to-end.

One Python service (FastAPI: WhatsApp webhook + REST API + ML pipeline
entrypoint) + a Vite/React dashboard + MongoDB. There's no real WhatsApp
account needed to exercise it — a built-in `/simulador` surface (both a
REST namespace and a frontend page) generates synthetic messages/polls/
votes through the same write path the real webhook will use later.
Drive it via `.claude/skills/run-mineriaopiniones/smoke.sh` (backend,
curl-based) and `chromium-cli` against the `/simulador` page (frontend).

All paths below are relative to the repo root
(`Documents/Proyectos/[mineriaOpiniones]/`).

## Prerequisites

- Docker (for MongoDB) — `docker compose` v2 CLI.
- Python 3.12+ with `venv`.
- Node.js with `npm` (frontend uses Vite 8 / React 19 — check `frontend/package.json` engines if install fails on an old Node).

## Setup

```bash
cd backend
cp .env.example .env        # MONGODB_URI, ENABLE_SIMULADOR=true, CORS_ORIGINS=http://localhost:5173
python -m venv .venv
source .venv/Scripts/activate   # git-bash on Windows; .venv/bin/activate on Linux/macOS
pip install -r requirements.txt

cd ../frontend
cp .env.example .env        # VITE_API_BASE_URL=http://localhost:8000
npm install
```

No build step for the backend (interpreted). Frontend build (`npm run build`) is only needed to ship static assets — `npm run dev` is what you use to drive it locally.

## Run (agent path)

The backend is driven with `curl` — no browser needed to prove the API
and the ML/simulador write path work. Run the whole thing with:

```bash
bash .claude/skills/run-mineriaopiniones/smoke.sh
```

What it does: `docker compose up -d mongo` → creates/reuses `backend/.venv` → `pip install` → launches `uvicorn app.main:app` on `127.0.0.1:8000` in the background, polling `/health` until it's up → POSTs a simulated encuesta, mensaje, and voto through `/simulador/*` → GETs `/simulador/mensajes`, `/encuestas`, `/topicos`, `/estadisticas` to confirm the data round-trips through Mongo. Kills the backend process on exit (`trap ... EXIT`). Backend log: `/tmp/mineriaopiniones-backend.log`.

Endpoints it exercises (see `backend/app/main.py`, `app/simulador/router.py`, `app/api/*.py`):

| method | path | notes |
|---|---|---|
| GET | `/health` | `{"status": "ok"}` |
| POST | `/simulador/encuestas` | body `{pregunta, opciones[]}` → returns `Encuesta` incl. `wa_poll_id` |
| POST | `/simulador/mensajes` | body `{usuario, texto, encuesta_id?}` |
| POST | `/simulador/votos` | body `{usuario, tipo: "voto"\|"reaccion", valor, encuesta_id?, mensaje_id?}` |
| GET | `/simulador/mensajes` | feed, newest first |
| GET | `/encuestas` | reads real Mongo data (not a stub) |
| GET | `/topicos`, `/estadisticas` | **still stubs** — always return `[]` / `{}` (see Gotchas) |

`/simulador/*` only mounts when `ENABLE_SIMULADOR=true` (default in `.env.example`) — see `app/config.py` / `app/main.py`.

### Frontend (browser-driven)

Start the dev server, then drive it with `chromium-cli` (see the
`playwright.md` example this skill was built from):

```bash
cd frontend && npm run dev &   # Vite default: http://localhost:5173
timeout 30 bash -c 'until curl -sf http://localhost:5173 >/dev/null; do sleep 1; done'
```

```bash
chromium-cli --session mineria <<'EOF'
nav http://localhost:5173/simulador
wait-for text=Simulador de comunidad WhatsApp
screenshot
fill input[placeholder="¿Qué tema les interesa más?"] Tema de prueba
fill input[placeholder="Opción A, Opción B, Opción C"] A, B
click text=Publicar encuesta
wait-for text=Tema de prueba
screenshot
console --errors
EOF
```

Screenshots land in `chromium_cli/sessions/mineria/screenshots/` (latest symlinked as `screenshot.png`). Stop the dev server with `lsof -ti:5173 -sTCP:LISTEN | xargs -r kill` (or the Windows equivalent — find the `node`/`vite` PID and kill it) before relaunching, to avoid `EADDRINUSE`.

The dashboard pages (`/`, topic detail, `/stats`) read `/topicos` and `/estadisticas`, which are still stubs returning empty data — expect an empty-state UI there, not a bug. `/simulador` is the only page with real data flowing through it right now.

## Run (human path)

```bash
docker compose up -d          # Mongo on localhost:27017
cd backend && uvicorn app.main:app --reload   # http://localhost:8000
cd frontend && npm run dev                     # http://localhost:5173, open /simulador
```

## Test

```bash
cd backend && pytest
```

`backend/pytest.ini` sets `testpaths = tests` — required because a bare `pytest` invocation breaks on the `[mineriaOpiniones]` brackets in the folder path (pytest's default collection treats them as a glob character class). Only `tests/test_health.py` exists so far (asserts `GET /health` → `200 {"status": "ok"}`).

No frontend test suite is configured yet (`frontend/package.json` has no `test` script) — `npm run lint` (`oxlint`) and `npx tsc -b` are the closest checks.

---

## Gotchas

- **`/topicos` and `/estadisticas` are hardcoded stubs** (`return []` / `return {}` with a `# TODO` comment) — they don't read Mongo yet. Don't expect the dashboard's Topics/Stats pages to show anything from data you feed via the simulador; only `/encuestas` and `/simulador/mensajes` are wired to real reads.
- **`origen` field distinguishes test vs. real data.** Everything written via `/simulador/*` gets `origen: "simulador"` on the Mongo doc (vs. `"whatsapp"` default) — useful if you're inspecting Mongo directly instead of trusting the API responses.
- **Poll voting keys off `wa_poll_id`, not Mongo `_id`.** `POST /simulador/votos` expects `encuesta_id` to be the `wa_poll_id` string returned by `POST /simulador/encuestas`, not the Mongo `_id` — the frontend (`SimuladorPage.tsx`) does this correctly (`postSimVoto(usuario, "voto", opcion, encuesta.wa_poll_id)`); a driver script that uses `_id` instead will silently write an orphaned vote.
- **`pytest` bare invocation breaks** on this path because of the `[mineriaOpiniones]` folder brackets — always run it from `backend/` where `pytest.ini` pins `testpaths`, don't run bare `pytest` from the repo root.

## Troubleshooting

- **`ModuleNotFoundError: app` when running pytest/uvicorn**: run from inside `backend/` with the venv active — both `app.main:app` and `tests/` assume `backend/` is the working directory / on `sys.path`.
- **CORS errors in the browser console hitting the API from the dashboard**: `CORS_ORIGINS` in `backend/.env` must include the frontend's actual origin (`http://localhost:5173` by default) — `app/main.py` builds the CORS allow-list straight from `settings.cors_origins_list`.
