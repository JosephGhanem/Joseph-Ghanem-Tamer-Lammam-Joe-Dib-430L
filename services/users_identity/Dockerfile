FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.lock.txt .
RUN pip install --no-cache-dir -r requirements.lock.txt \
    && useradd --system --uid 10001 service
COPY services services
COPY shared shared
COPY migrations migrations
COPY alembic.ini .
USER service
EXPOSE 8001
CMD ["python", "-m", "uvicorn", "services.users_identity.main:app", "--host", "0.0.0.0", "--port", "8001", "--no-proxy-headers"]
