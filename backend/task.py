from backend.celery_worker import celery_app
from backend.inference import TrafficInference
from backend.database import SessionLocal
from backend.models import VideoResult
from backend.result_service import save_result
import cv2
from prometheus_client import Counter
from backend.database import save_result



model = None

@celery_app.on_after_configure.connect
def load_model(sender, **kwargs):
    global model
    model = TrafficInference()

VIDEO_COUNTER = Counter(
    "videos_processed_total",
    "Total number of processed videos"
)

@celery_app.task(bind=True)
def process_video_task(self, video_path):
   

    VIDEO_COUNTER.inc()

    model = TrafficInference()
    state = model.init_state()

    cap = cv2.VideoCapture(video_path)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame, state = model.process_frame(frame, state)

    cap.release()
    # Save results to database
    save_result(self.request.id, results)


    return state["counts"]

    
 