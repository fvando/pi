FROM python:3.11-slim

RUN pip install --no-cache-dir mlflow==2.16.2 "sqlalchemy<2.1"

RUN mkdir -p /mlflow/artifacts

EXPOSE 5000
