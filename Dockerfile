FROM python:3.13-slim

# Install uv for fast package management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
ENV UV_SYSTEM_PYTHON=1

WORKDIR /app

COPY --link requirements.txt .

RUN uv pip install -r requirements.txt

COPY --link . .
# Expose the app port
EXPOSE 8080
# Run the app using uv
CMD ["uv", "run", "main.py"]