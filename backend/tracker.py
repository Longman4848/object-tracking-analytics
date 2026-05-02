from ultralytics import YOLO
import numpy as np
model = YOLO("best.pt")

# backend/tracker.py


class Tracker:

    def __init__(self):
        self.tracks = {}

    def update(self, detections):

        tracked_objects = []

        for box in detections.boxes:

            x1, y1, x2, y2 = box.xyxy[0]
            cls = int(box.cls[0])

            tracked_objects.append({
                "bbox": [x1, y1, x2, y2],
                "class": cls
            })

        return tracked_objects