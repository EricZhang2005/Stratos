# Simple, production-friendly image for the Webull engine dashboard + API
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_HOME=/app \
    TZ=America/New_York

WORKDIR ${APP_HOME}

# System deps (add others as needed, e.g. build-essential if you compile libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl tzdata \
    && rm -rf /var/lib/apt/lists/*

# Copy project
# Expecting layout:
#   /app/webull_engine/...
#   /app/Makefile (optional)
COPY . .

# Install Python deps
# RUN python -m pip install --upgrade pip \
#  && pip install -r requirements.txt

RUN python -m pip install --upgrade pip \
 && pip install -r requirements.txt

# Create a non-root user
RUN useradd -m appuser
USER appuser

# Expose FastAPI port
EXPOSE 8000

# Default command (prod). For dev hot-reload, use docker-compose override below.
# CMD ["uvicorn", "Stratos.app.main:app", "--host", "0.0.0.0", "--port", "8000"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]