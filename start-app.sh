#!/usr/bin/env bash
# Starts the factory app on this computer. Needs Python 3.11 or newer.
set -euo pipefail
cd "$(dirname "$0")"
# A set-up that was cut off leaves a .venv that cannot run. Make it again then.
.venv/bin/python -m pip --version >/dev/null 2>&1 || python3 -m venv --clear .venv
.venv/bin/python -m pip install --quiet --disable-pip-version-check --require-hashes -r requirements-app.txt
PYTHONPATH=src exec .venv/bin/python -m factory.web "$@"
