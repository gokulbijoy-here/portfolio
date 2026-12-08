
#!/bin/bash
set -e

echo "Creating Python virtual environment..."
uv venv .venv --python "$(command -v python3)"

echo "Installing Python dependencies..."
uv pip install --python .venv/bin/python -r requirements.txt

echo "Collecting Django static files..."
.venv/bin/python manage.py collectstatic --noinput

echo "Preparing static build directory..."
mkdir -p staticfiles_build/static
cp -r staticfiles/. staticfiles_build/static/

echo "Build completed successfully!"
