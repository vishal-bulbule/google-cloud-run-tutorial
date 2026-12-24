FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# one worker, many threads: one instance can serve many customers at once (that is what concurrency means)
CMD exec gunicorn --bind :$PORT --workers 1 --threads 80 --timeout 0 app:app
