# ── Stage 1: builder ────────────────────────────────────────────────
# We use a full Python image to install dependencies.
# "3.12-slim" is the minimal Debian-based Python image — not "alpine"
# because alpine has musl libc which causes issues with some Python packages.
FROM python:3.12-slim AS builder

# Set the working directory inside the container
WORKDIR /app

# Copy ONLY requirements first — before copying app code.
# Why? Docker layer caching. If requirements.txt hasn't changed,
# Docker reuses the cached pip install layer even if your code changed.
# This makes rebuilds go from 60 seconds to 3 seconds.
COPY requirements.txt .

# Install dependencies into an isolated directory.
# --no-cache-dir keeps the image smaller (no pip cache stored).
RUN pip install --no-cache-dir --user -r requirements.txt

# ── Stage 2: runtime ─────────────────────────────────────────────────
# Multi-stage build: we start fresh with a clean slim image.
# This means build tools (gcc, pip itself) are NOT in the final image.
# Result: smaller, more secure production image.
FROM python:3.12-slim AS runtime

# Security best practice: never run as root inside a container.
# If an attacker exploits your app, they get a low-privilege user,
# not root access to the host system.
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

# Copy the installed packages from the builder stage only
COPY --from=builder /root/.local /home/appuser/.local

# Copy application source code
COPY app/ ./app/

# Copy environment template (not .env — that has secrets)
COPY .env.example .env.example

# Set environment variables
# PYTHONUNBUFFERED: print logs immediately without buffering
# PYTHONDONTWRITEBYTECODE: don't write .pyc files (cleaner container)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH=/home/appuser/.local/bin:$PATH \
    APP_ENV=production \
    PORT=5000

# Switch to non-root user
USER appuser

# Tell Docker which port the app listens on.
# This is documentation only — it doesn't actually publish the port.
EXPOSE 5000

# Health check: Docker itself will ping /health every 30 seconds.
# If it fails 3 times in a row, the container is marked "unhealthy".
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"

# Gunicorn is our production WSGI server.
# 4 workers handle concurrent requests (rule of thumb: 2 × CPU cores + 1).
# We bind to 0.0.0.0 so the container accepts connections from outside.
CMD ["gunicorn", "--workers", "4", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "app.main:app"]
