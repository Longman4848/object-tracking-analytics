# backend/api_server.py
import cv2
import json
import requests
import redis
import numpy as np
from fastapi import FastAPI, UploadFile, File
from starlette.responses import StreamingResponse

app = FastAPI()

REDIS_HOST = "localhost"
r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

BENTO_URL = "http://localhost:3000/predict"  # BentoML default


def call_bento(frame: np.ndarray):
    response = requests.post(
        BENTO_URL,
        data=frame.tobytes(),
        headers={"Content-Type": "application/octet-stream"}
    )
    return response.json()


def process_video(video_path: str, stream_id: str):
    cap = cv2.VideoCapture(video_path)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # resize for speed (important for production)
        frame_small = cv2.resize(frame, (640, 640))

        # call BentoML
        result = call_bento(frame_small)

        # store state in Redis
        r.set(stream_id, json.dumps(result))

        # encode frame
        _, buffer = cv2.imencode(".jpg", frame)

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" +
            buffer.tobytes() +
            b"\r\n"
        )

    cap.release()


@app.post("/upload_video")
async def upload_video(file: UploadFile = File(...)):
    path = f"temp_{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    return {"video_path": path}


@app.get("/stream/{video_path}/{stream_id}")
def stream(video_path: str, stream_id: str):

    return StreamingResponse(
        process_video(video_path, stream_id),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/counts/{stream_id}")
def get_counts(stream_id: str):
    data = r.get(stream_id)
    return json.loads(data) if data else {}

# s3 video-analytic-s3-mlflow 
# RDS master-username: mlflow password: JyzHUG9IOMv03GrYC45l 
# endpoint: mlflow-database.chae4scoqaqm.eu-north-1.rds.amazonaws.com
#  s3://video-analytic-s3-mlflow /
#uvicorn backend.main:app --reload
#Master password: MlflowPass2026
#mlflow server \ --backend-store-uri postgresql://mlflow-database:JyzHUG9IOMv03GrYC45l@mlflow-database.chae4scoqaqm.eu-north-1.rds.amazonaws.com:5432/mlflow \ --default-artifact-root s3://video-analytic-s3-mlflow/ \ --host 0.0.0.0 --port 5000