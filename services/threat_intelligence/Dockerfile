FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.lock.txt .
RUN pip install --no-cache-dir -r requirements.lock.txt && useradd --uid 10001 --create-home service
COPY alembic.ini .
COPY migrations migrations
COPY shared shared
COPY services services
COPY scripts scripts
USER service
EXPOSE 8004
CMD ["python", "-m", "uvicorn", "services.threat_intelligence.main:app", "--host", "0.0.0.0", "--port", "8004"]
