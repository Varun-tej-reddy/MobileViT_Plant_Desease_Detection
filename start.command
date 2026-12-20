#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
if [ ! -x .venv/bin/python ]; then
    echo "Create this frontend's .venv following README.md first."
    exit 1
fi
exec .venv/bin/python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port "${UI_PORT:-8501}" "$@"
