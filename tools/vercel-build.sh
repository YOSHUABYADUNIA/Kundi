#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

python3 -m venv --clear /tmp/kundi-venv
/tmp/kundi-venv/bin/pip install --quiet --upgrade pip
/tmp/kundi-venv/bin/pip install --quiet -r requirements.txt alembic==1.20.1
/tmp/kundi-venv/bin/python -c "import alembic; print('alembic OK', alembic.__version__)"

cd packages/py/db
PYTHONPATH=../env/src /tmp/kundi-venv/bin/python -m alembic -c alembic.ini upgrade head
