# Backend Dockerfile

FROM python:3.11-slim

WORKDIR /app

RUN apt-get update

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV BACKEND_PORT 8080

EXPOSE ${BACKEND_PORT}

CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${BACKEND_PORT} main:app"]
