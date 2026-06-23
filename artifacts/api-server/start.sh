#!/bin/bash
# Start the Python FastAPI server
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Use the virtual environment
export PATH="$SCRIPT_DIR/.venv/bin:$PATH"

exec uvicorn main:app --host 0.0.0.0 --port "${PORT:-8080}" --reload
