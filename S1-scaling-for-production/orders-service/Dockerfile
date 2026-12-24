FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
# one process with 80 threads: one instance can serve many customers at the same time
CMD exec gunicorn --bind :$PORT --workers 1 --threads 80 app:app
