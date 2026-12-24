FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
# Cloud Run tells us the port in $PORT
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 app:app
