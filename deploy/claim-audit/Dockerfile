FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN python -m pip install --no-cache-dir gunicorn==27.0.1
COPY check_rates.py service.py LICENSE ./
USER 10001:10001
EXPOSE 8080
CMD ["sh", "-c", "exec python -m gunicorn --bind 0.0.0.0:${PORT:-8080} --no-control-socket --workers 1 --threads 4 --timeout 30 service:app"]
