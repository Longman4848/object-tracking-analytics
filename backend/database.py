from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from sqlalchemy.orm import sessionmaker, declarative_base



DATABASE_URL = "postgresql://user:password@db:5432/analytics"

# Add pool settings for scalability
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def save_result(task_id, result):
    db = SessionLocal()

    try:
        db_result = VideoResult(
            task_id=task_id,
            result=result
        )

        db.add(db_result)
        db.commit()

    except Exception as e:
        db.rollback()
        raise e

    finally:
        db.close()