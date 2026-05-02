# backend/inference.py

import time
import cv2
import mlflow.pyfunc
import bentoml


class TrafficInference:
    def __init__(self):
        self.model = bentoml.mlflow.get("yolov8n-traffic-model:latest").load_model()
        

    def init_state(self):
        return {
            "counts": {
                "car": 0,
                "bus": 0,
                "truck": 0,
                "motorcycle": 0,
                "bicycle": 0,
                "tricycle": 0
            },
            "track_history": {},
            "counted_ids": set()
        }

    def process_frame(self, frame, state):
        start = time.time()

        results = self.model.predict(frame)  # FIXED

        end = time.time()

        latency = end - start
        fps = 1 / latency if latency > 0 else 0

        # ⚠️ MLflow PyFunc won't return YOLO boxes directly
        # So assume your logged model returns detections in dict/list form

        detections = []

        # SAFE fallback (until you standardize output)
        return frame, state, fps, latency, detections
    
#For #testing the Latenct and FPS
    #Invoke-RestMethod -Uri "http://127.0.0.1:8000/process_frame?video_path=test_video.mp4" -Method POST