from sqlalchemy import Column, Integer, String, JSON
from backend.database import Base

class VideoResult(Base):
    __tablename__ = "video_results"

    id = Column(Integer, primary_key=True)
    task_id = Column(String)
    result = Column(JSON)