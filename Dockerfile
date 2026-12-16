FROM python:3.12-slim

WORKDIR /app
COPY main.py .

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

USER 1001

CMD ["python", "main.py"]
