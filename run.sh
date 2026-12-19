#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# 1. Levantar el servidor en segundo plano
uv run uvicorn main:app --app-dir "$SCRIPT_DIR" >/dev/null 2>&1 &
SERVER_PID=$!

# Cerrar el servidor automáticamente al salir del script
trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT

# Dar un momento para que arranque el servidor
sleep 2

# 2. Abrir el HTML (o la URL del servidor, por ejemplo http://127.0.0.1:8000)
HTML_FILE="$SCRIPT_DIR/index.html"
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$HTML_FILE" >/dev/null 2>&1 &
  BROWSER_PID=$!
elif command -v open >/dev/null 2>&1; then
  open "$HTML_FILE" &
  BROWSER_PID=$!
else
  echo "Abre manualmente: $HTML_FILE"
  BROWSER_PID=""
fi

# Esperar a los procesos en segundo plano si los hay
if [ -n "${BROWSER_PID:-}" ]; then
  wait "$SERVER_PID" "$BROWSER_PID"
else
  wait "$SERVER_PID"
fi