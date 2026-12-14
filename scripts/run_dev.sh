#!/usr/bin/env bash
# Start EnergiSense API + static dashboard in two background processes.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT/.venv"

if [[ ! -x "$VENV/bin/python" ]]; then
  echo "Virtualenv missing. Create it first:"
  echo "  python3 -m venv '$ROOT/.venv'"
  echo "  '$ROOT/.venv/bin/pip' install -r '$ROOT/app/backend/requirements.txt' -r '$ROOT/app/ml/requirements.txt'"
  exit 1
fi

echo "Starting API on http://127.0.0.1:8000 ..."
"$VENV/bin/python" -m uvicorn app.backend.main:app --app-dir "$ROOT" --host 127.0.0.1 --port 8000 &
API_PID=$!

echo "Starting dashboard on http://127.0.0.1:3000 ..."
python3 -m http.server 3000 --directory "$ROOT/app/frontend" &
WEB_PID=$!

echo "API PID=$API_PID  Dashboard PID=$WEB_PID"
echo "Press Ctrl+C to stop both."
trap 'kill $API_PID $WEB_PID 2>/dev/null || true' INT TERM
wait
