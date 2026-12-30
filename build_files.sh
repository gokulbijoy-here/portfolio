#!/bin/bash
set -e

# Use an isolated virtualenv so uv/PEP 668 externally-managed-environment is respected.
if command -v uv >/dev/null 2>&1; then
  uv venv .build_venv --python "$(command -v python3)"
  uv pip install --python .build_venv/bin/python -r requirements.txt
else
  python3 -m venv .build_venv
  .build_venv/bin/pip install -r requirements.txt
fi

.build_venv/bin/python manage.py collectstatic --noinput --clear

if [ "${VERCEL_ENV:-}" = "production" ]; then
  .build_venv/bin/python manage.py migrate projects 0002_applypilot --noinput
fi

mkdir -p staticfiles_build/static
cp -r staticfiles/. staticfiles_build/static/
rm -rf .build_venv
