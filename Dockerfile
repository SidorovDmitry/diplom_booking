
FROM python:3.13-slim-bookworm as builder

RUN apt-get update && apt-get install -y gcc g++

WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: runtime
FROM python:3.13-slim-bookworm

RUN useradd --create-home --shell /bin/bash app
WORKDIR /home/app

# Копируем зависимости из builder stage
COPY --from=builder /root/.local /home/app/.local
COPY --chown=app:app . .

USER app

ENV PATH="/home/app/.local/bin:${PATH}"
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]