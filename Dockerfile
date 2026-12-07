# Production image for ShiftWise AI.
# Build:  docker build -t shiftwise-ai .
# Run:    see docs/deployment.md
FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/ktwerts/495-group6" \
      org.opencontainers.image.description="ShiftWise AI: workforce scheduling with AI staffing forecasts"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SHIFTWISE_ENV=production

WORKDIR /app

# Install dependencies first so code changes don't invalidate this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py .

# Run as an unprivileged user. The database and trained model live in
# /app/instance, which is a volume so data survives container upgrades.
RUN useradd --create-home --uid 1000 shiftwise \
    && mkdir -p /app/instance \
    && chown shiftwise:shiftwise /app/instance
USER shiftwise
VOLUME ["/app/instance"]

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"]

# Waitress is a production WSGI server; `python run.py` is only for development.
CMD ["waitress-serve", "--host=0.0.0.0", "--port=8000", "--threads=8", "run:app"]
