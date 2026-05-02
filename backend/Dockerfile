FROM python:3.13.12

WORKDIR /app

COPY . .

RUN pip install fastapi uvicorn prometheus_client opencv-python ultralytics

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]