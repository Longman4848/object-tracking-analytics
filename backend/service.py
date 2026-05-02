
import numpy as np
import bentoml
from PIL import Image

# Load model
model_ref = bentoml.models.get("yolov8n-traffic-model:latest")
model = model_ref.load_model()

svc = bentoml.Service("traffic_service")

@svc.api(input=bentoml.io.Image(), output=bentoml.io.JSON())
def predict(image: Image.Image):
    img = np.array(image)

    results = model(img)

    detections = []

    if isinstance(results, list):
        results = results[0]

    if hasattr(results, "boxes") and results.boxes is not None:
        for box in results.boxes:
            detections.append({
                "xyxy": box.xyxy[0].tolist(),
                "confidence": float(box.conf[0]),
                "class_id": int(box.cls[0]),
            })

    return {
        "num_detections": len(detections),
        "detections": detections
    }