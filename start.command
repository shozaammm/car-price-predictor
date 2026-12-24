#!/bin/sh
# Double-click to open the app.
cd "$(dirname "$0")" || exit 1
(sleep 2; open http://localhost:8601) &
exec .venv/bin/uvicorn web:app --port 8601
