FROM python:3.12.10-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8000
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check
COPY alembic.ini .
COPY migrations migrations
COPY app app
USER 10001:10001
CMD ["sh", "-ec", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port \"$PORT\""]
