#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KARATE_DIR="$ROOT/karate"
PYTHON="$ROOT/.venv/bin/python"
PORT="${KARATE_PORT:-8001}"
BASE_URL="http://127.0.0.1:${PORT}"
SETTINGS="config.settings_karate"
JAVA_HOME="${JAVA_HOME:-/Library/Java/JavaVirtualMachines/amazon-corretto-21.jdk/Contents/Home}"

export DJANGO_SETTINGS_MODULE="$SETTINGS"
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"

cd "$ROOT"
rm -f "$KARATE_DIR/mock_db.sqlite3"
"$PYTHON" manage.py migrate --noinput
"$PYTHON" manage.py seed_karate

"$PYTHON" manage.py runserver --noreload "127.0.0.1:${PORT}" > /tmp/karate-django.log 2>&1 &
SERVER_PID=$!
cleanup() {
  kill "$SERVER_PID" 2>/dev/null || true
  wait "$SERVER_PID" 2>/dev/null || true
}
trap cleanup EXIT

for _ in $(seq 1 30); do
  if curl -sf "${BASE_URL}/api/health-check/" >/dev/null; then
    break
  fi
  sleep 0.2
done

curl -sf "${BASE_URL}/api/health-check/" >/dev/null

cd "$KARATE_DIR"
mvn test -DbaseUrl="$BASE_URL"
