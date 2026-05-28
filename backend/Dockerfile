FROM python:3.10

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN apt-get update && apt-get install -y netcat-openbsd

EXPOSE 8000

CMD sh -c "while ! nc -z db 5432; do echo 'Waiting for DB...'; sleep 2; done; uvicorn app.main:app --host 0.0.0.0 --port 8000"