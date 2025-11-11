# syntax=docker/dockerfile:1.4

# Use Python 3.13 slim (matching your .python-version)
FROM python:3.13-slim

# Install uv for fast package management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
ENV UV_SYSTEM_PYTHON=1

WORKDIR /app

# Copy dependency files first (for better layer caching)
COPY --link pyproject.toml uv.lock ./

# Install dependencies using uv (much faster than pip)
RUN uv sync --frozen --no-dev

COPY --link app.py ./
COPY --link custom.css ./
COPY --link utils/ ./utils/
COPY --link plotting/ ./plotting/

COPY --link config/ ./config/
COPY --link assets/ ./assets/
COPY --link data/ ./data/

# Expose port
EXPOSE 8080

# Create non-root user for security
RUN useradd -m -u 1000 app_user && \
    chown -R app_user:app_user /app
USER app_user

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

# Set environment variables for better Python behavior
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Run marimo app
CMD ["marimo", "run", "app.py", "--host", "0.0.0.0", "-p", "8080"]
