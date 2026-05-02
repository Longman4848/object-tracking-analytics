from backend.database import SessionLocal
from backend.models import VideoResult

def save_result(task_id, result):
    db = SessionLocal()

    try:
        db_result = VideoResult(
            task_id=task_id,
            result=result
        )

        db.add(db_result)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()