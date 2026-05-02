import time
from collections import deque
import numpy as np

import time


from collections import deque
import numpy as np
import threading


class MetricsEngine:
    """
    Production-grade metrics engine for:
    - FastAPI inference endpoints
    - Prometheus scraping
    - Grafana visualization
    """

    def __init__(self, window_size: int = 50):
        self.lock = threading.Lock()

        # Rolling windows (bounded memory)
        self.latencies = deque(maxlen=window_size)
        self.fps_window = deque(maxlen=window_size)
        self.confidences = deque(maxlen=200)

        # FPS tracking state
        self.frame_count = 0
        self.last_fps_time = time.time()

    # -----------------------------
    # CORE UPDATE FUNCTION
    # -----------------------------
    def update(self, start: float, end: float, detections: list):
        latency = max(end - start, 1e-6)

        with self.lock:
            # latency tracking
            self.latencies.append(latency)

            # FPS tracking (time-window based, correct method)
            self.frame_count += 1
            now = time.time()
            elapsed = now - self.last_fps_time

            if elapsed >= 1.0:
                fps = self.frame_count / elapsed
                self.fps_window.append(fps)

                self.frame_count = 0
                self.last_fps_time = now

            # confidence tracking (safe extraction)
            if detections:
                for d in detections:
                    if isinstance(d, dict) and "confidence" in d:
                        self.confidences.append(float(d["confidence"]))

    # -----------------------------
    # METRICS
    # -----------------------------
    def fps(self) -> float:
        with self.lock:
            return float(np.mean(self.fps_window)) if self.fps_window else 0.0

    def latency(self) -> float:
        with self.lock:
            return float(np.mean(self.latencies)) if self.latencies else 0.0

    def proxy_accuracy(self) -> float:
        """
        NOT real accuracy.
        This is a confidence-based proxy metric.
        """
        with self.lock:
            if not self.confidences:
                return 0.0

            conf = np.array(self.confidences)

            # robust metric (not just mean)
            return float(np.mean(conf))
        

        
# class MetricsEngine:
#     def __init__(self):
#         self.frame_times = deque(maxlen=50)
#         self.confidences = deque(maxlen=100)
#         self.total_frames = 0

#     def update(self, start, end, detections):
#         latency = max(end - start, 1e-6)
#         self._latency = latency
#         self._fps = 1.0 / latency

#         if detections:
#             avg_conf = sum(d["confidence"] for d in detections) / len(detections)
#         else:
#             avg_conf = 0

#         self._accuracy = avg_conf

# #--------
#     # def update(self, start, end, detections):
#     #     latency = end - start
#     #     self.frame_times.append(latency)
#     #     self.total_frames += 1

#     #     # store detection confidences
#     #     for det in detections:
#     #         self.confidences.append(det["confidence"])
# #---------

#     def fps(self):
#         if not self.frame_times:
#             return 0
#         return 1 / (sum(self.frame_times) / len(self.frame_times))

#     def latency(self):
#         if not self.frame_times:
#             return 0
#         return sum(self.frame_times) / len(self.frame_times)

#     def proxy_accuracy(self):
#         if not self.confidences:
#            return 0

#         mean_conf = np.mean(self.confidences)
#         std_conf = np.std(self.confidences)

#         stability_score = 1 - std_conf

#         return 0.7 * mean_conf + 0.3 * stability_score