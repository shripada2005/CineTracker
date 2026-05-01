# ============================================================
# CS348 Movie Tracker — Cloud Run Dockerfile
# ============================================================

FROM python:3.11-slim

# Prevents Python from writing .pyc files and buffers stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Cloud Run injects $PORT; gunicorn binds to it
CMD exec gunicorn --bind :$PORT --workers 2 --threads 4 --timeout 60 app:app
