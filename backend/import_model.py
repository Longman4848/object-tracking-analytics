import os
import logging
import mlflow
import bentoml
from mlflow.tracking import MlflowClient
from dotenv import load_dotenv


# Load environment variables
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR / ".env"

print("Loading .env from:", env_path)

load_dotenv(dotenv_path=env_path, override=True)

print(" URI:", os.getenv("MLFLOW_TRACKING_URI"))


MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")
MLFLOW_TRACKING_USERNAME = os.getenv("MLFLOW_TRACKING_USERNAME")
MLFLOW_TRACKING_PASSWORD = os.getenv("MLFLOW_TRACKING_PASSWORD")

MODEL_NAME = "yolov8n-traffic-model"
MODEL_STAGE = "Production"

# -----------------------------
# Logging setup
# -----------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------------
# Validate environment
# -----------------------------
if not MLFLOW_TRACKING_URI:
    raise ValueError("MLFLOW_TRACKING_URI is not set")

# Set MLflow config
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)

if MLFLOW_TRACKING_USERNAME and MLFLOW_TRACKING_PASSWORD:
    os.environ["MLFLOW_TRACKING_USERNAME"] = MLFLOW_TRACKING_USERNAME
    os.environ["MLFLOW_TRACKING_PASSWORD"] = MLFLOW_TRACKING_PASSWORD

# -----------------------------
# Import function
# -----------------------------
def import_model():
    model_uri = f"models:/{MODEL_NAME}/{MODEL_STAGE}"

    try:
        logger.info(f"🔌 Connecting to MLflow at {MLFLOW_TRACKING_URI}")

        # Check registry access
        client = MlflowClient()
        versions = client.get_latest_versions(MODEL_NAME, stages=[MODEL_STAGE])

        if not versions:
            raise Exception(f"No model found in stage '{MODEL_STAGE}'")

        logger.info(f"📦 Found model version: {versions[0].version}")

    except Exception as e:
        logger.error("❌ MLflow connection failed")
        logger.error(e)
        return

    try:
        # Idempotency check
        existing = [m for m in bentoml.models.list() if MODEL_NAME in m.tag.name]

        if existing:
            logger.info(" Model already exists in BentoML store. Skipping import.")
            return

        logger.info(f"📥 Importing model: {model_uri}")

        bento_model = bentoml.mlflow.import_model(
            name=MODEL_NAME,
            model_uri=model_uri
        )

        logger.info(f"Imported successfully: {bento_model}")

    except Exception as e:
        logger.error(" BentoML import failed")
        logger.error(e)


if __name__ == "__main__":
    import_model()