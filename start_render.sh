#!/usr/bin/env bash
set -e

mkdir -p data

FASTAPI_INTERNAL_PORT="${FASTAPI_INTERNAL_PORT:-8000}"
export API_BASE_URL="http://127.0.0.1:${FASTAPI_INTERNAL_PORT}"

uvicorn app.main:app --host 127.0.0.1 --port "${FASTAPI_INTERNAL_PORT}" &
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0 --server.port "${PORT:-8501}" --server.headless true
