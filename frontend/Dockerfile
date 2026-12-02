FROM python:3.13-slim

WORKDIR /app

RUN apt-get update

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FRONTEND_PORT 80

EXPOSE ${FRONTEND_PORT}

CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${FRONTEND_PORT} main:app"]