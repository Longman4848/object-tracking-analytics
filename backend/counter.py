# backend/counter.py

class VehicleCounter:

    def __init__(self, line_y=400):

        self.line_y = line_y

        self.counts = {
            "car":0,
            "bus":0,
            "truck":0,
            "motorcycle":0,
            "bicycle":0,
            "tricycle":0
        }

        self.counted_ids = set()

    def update(self, tracked_objects):

        for obj in tracked_objects:

            x1, y1, x2, y2 = obj["bbox"]

            center_y = (y1 + y2) / 2

            if center_y > self.line_y:

                cls = obj["class"]

                if cls not in self.counted_ids:

                    self.counts[cls] += 1
                    self.counted_ids.add(cls)

        return self.counts