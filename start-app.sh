#!/usr/bin/env bash
# Starts the factory app on this computer. Needs Python 3.11 or newer.
set -euo pipefail
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet --disable-pip-version-check --require-hashes -r requirements-app.txt
PYTHONPATH=src exec .venv/bin/python -m factory.web "$@"
