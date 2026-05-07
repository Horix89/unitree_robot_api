FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Si el SDK está disponible localmente, descommentar:
# COPY ../unitree_sdk2_python /sdk
# RUN pip install --no-cache-dir -e /sdk

COPY app/ ./app/

ENV LOG_LEVEL=INFO
CMD uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level ${LOG_LEVEL}
