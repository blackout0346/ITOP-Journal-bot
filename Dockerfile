FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py main.py ./
COPY model ./model
COPY store ./store
COPY Services ./Services
COPY Controllers ./Controllers
COPY Middleware ./Middleware
COPY View ./View
COPY WebApp ./WebApp

EXPOSE 8080

CMD ["python", "main.py"]
