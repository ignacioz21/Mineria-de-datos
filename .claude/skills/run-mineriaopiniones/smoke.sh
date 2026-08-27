#!/usr/bin/env bash
# Driver for run-mineriaopiniones: brings up Mongo + the FastAPI backend,
# then exercises the /simulador write path and the read endpoints the
# frontend dashboard consumes. Run from anywhere; paths are resolved
# relative to this script.
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SKILL_DIR/../../.." && pwd)"
BACKEND_DIR="$ROOT/backend"
LOG="/tmp/mineriaopiniones-backend.log"
PORT=8000
BASE="http://127.0.0.1:$PORT"

echo "== 1/5 Mongo (docker compose) =="
(cd "$ROOT" && docker compose up -d mongo)

echo "== 2/5 Backend venv + deps =="
cd "$BACKEND_DIR"
[ -f .env ] || cp .env.example .env
[ -d .venv ] || python -m venv .venv
# shellcheck disable=SC1091
source .venv/Scripts/activate 2>/dev/null || source .venv/bin/activate
pip install -q -r requirements.txt

echo "== 3/5 Launch backend (uvicorn, background) =="
uvicorn app.main:app --host 127.0.0.1 --port "$PORT" > "$LOG" 2>&1 &
BACKEND_PID=$!
cleanup() { kill "$BACKEND_PID" 2>/dev/null || true; }
trap cleanup EXIT

echo "waiting for $BASE/health ..."
for _ in $(seq 1 30); do
  curl -sf "$BASE/health" >/dev/null 2>&1 && break
  sleep 1
done
curl -sf "$BASE/health"; echo

echo "== 4/5 Simulador write path =="
ENC_JSON=$(curl -sf -X POST "$BASE/simulador/encuestas" \
  -H 'Content-Type: application/json' \
  -d '{"pregunta":"¿Qué tema preferís?","opciones":["A","B"]}')
echo "$ENC_JSON"
POLL_ID=$(python -c "import sys,json; print(json.loads(sys.argv[1])['wa_poll_id'])" "$ENC_JSON")

curl -sf -X POST "$BASE/simulador/mensajes" \
  -H 'Content-Type: application/json' \
  -d '{"usuario":"Ana","texto":"mensaje de prueba"}'; echo

curl -sf -X POST "$BASE/simulador/votos" \
  -H 'Content-Type: application/json' \
  -d "{\"usuario\":\"Ana\",\"tipo\":\"voto\",\"valor\":\"A\",\"encuesta_id\":\"$POLL_ID\"}"; echo

echo "== 5/5 Read endpoints the frontend hits =="
curl -sf "$BASE/simulador/mensajes"; echo
curl -sf "$BASE/encuestas"; echo
curl -sf "$BASE/topicos"; echo
curl -sf "$BASE/estadisticas"; echo

echo "== done, backend log at $LOG =="
