#!/bin/bash
set -e

# Always run from the api-server directory regardless of working directory
cd "$(dirname "${BASH_SOURCE[0]}")"

# Use the virtual environment
export PATH="$(pwd)/.venv/bin:$PATH"

exec uvicorn main:app --host 0.0.0.0 --port "${PORT:-8080}" --reload
