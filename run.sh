#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$PROJECT_DIR/venv/bin/python3"
LOG_DIR="$PROJECT_DIR/logs"

mkdir -p "$LOG_DIR"
cd "$PROJECT_DIR"

if [[ ! -x "$PYTHON" ]]; then
    echo "[ERROR] Python virtual environment not found: $PYTHON" >&2
    exit 1
fi

if [[ ! -f "$PROJECT_DIR/.env" ]]; then
    echo "[WARN] .env file not found" >&2
fi

exec 9>"$PROJECT_DIR/.coinwatch.lock"
flock -n 9 || {
    echo "$(date) already running, skip" >> "$LOG_DIR/cron.log"
    exit 0
}

echo "===== $(date '+%F %T') =====" >> "$LOG_DIR/cron.log"

timeout 15m "$PYTHON" main.py >> "$LOG_DIR/cron.log" 2>&1
