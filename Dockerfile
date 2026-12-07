FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY spotify_cli/ ./spotify_cli/

# Run as a normal user, not root
RUN useradd --create-home appuser
USER appuser

ENTRYPOINT ["python", "-m", "spotify_cli"]
CMD ["help"]
