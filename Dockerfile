FROM python:3.12-slim

WORKDIR /app

# Сначала только зависимости — слой кешируется Docker'ом, пересобирается
# только при изменении requirements.txt, а не при каждом изменении кода.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY alembic ./alembic
COPY alembic.ini .

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
