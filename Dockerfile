FROM python:3.12-slim

WORKDIR /app

COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ backend/
COPY config/ config/
COPY data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db

ENV PYTHONUNBUFFERED=1
EXPOSE 8088

CMD ["sh", "-c", "uvicorn backend.app.api.main:app --host 0.0.0.0 --port ${PORT:-8088}"]
