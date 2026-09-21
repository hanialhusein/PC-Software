FROM python:3.12-slim

# Unbuffered output so `docker logs` shows prints immediately;
# no .pyc files so the non-root user never needs write access to /app.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Run as an unprivileged user instead of root.
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin app

# Install dependencies first: this layer is reused until requirements.txt changes.
COPY requirements.txt .
RUN pip install -r requirements.txt

# App code last (secrets and junk are excluded by .dockerignore).
COPY --chown=app:app . .

USER 10001

CMD ["python", "bot.py"]
