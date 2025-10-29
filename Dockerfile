# --- backend/Dockerfile ---
FROM python:3.11-slim

WORKDIR /app

# System deps (build + watchdog file notifications)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl && \
    rm -rf /var/lib/apt/lists/*

# Copy only requirements first for layer caching
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy project
COPY . /app

# SQLite/data & logs directories
RUN mkdir -p /app/data /app/logs

# Env expected at runtime: OPENAI_API_KEY, SLACK_WEBHOOK, CORS_ORIGINS (optional)
ENV PYTHONUNBUFFERED=1

EXPOSE 8000
CMD ["uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
