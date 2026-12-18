import logging
import os

import httpx
from fastapi import FastAPI, UploadFile
from pydantic import BaseModel, Field

from .model import MODEL_PATH, predict_risk
from .seq_logging import configure_seq_logging

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
MLFLOW_MODEL_NAME = os.getenv("MLFLOW_MODEL_NAME", "driver-risk-classifier")
SEQ_URL = os.getenv("SEQ_URL", "http://seq:5341")

logging.basicConfig(level=logging.INFO)
configure_seq_logging("perception")
logger = logging.getLogger("perception")

app = FastAPI(title="Perception Service")


class RiskPrediction(BaseModel):
    risk_score: float = Field(serialization_alias="riskScore")
    risk_category: str = Field(serialization_alias="mainCategory")


@app.post("/predict", response_model=RiskPrediction, response_model_by_alias=True)
async def predict(image: UploadFile) -> RiskPrediction:
    image_bytes = await image.read()
    risk_score, category = predict_risk(image_bytes)
    logger.info("Predicted risk_score=%.3f category=%s for %s", risk_score, category, image.filename)
    return RiskPrediction(risk_score=risk_score, risk_category=category)


class ModelStatus(BaseModel):
    is_trained: bool = Field(serialization_alias="isTrained")
    mode: str = Field(serialization_alias="mode")
    version: str | None = Field(default=None, serialization_alias="version")
    stage: str | None = Field(default=None, serialization_alias="stage")
    metrics: dict = Field(default_factory=dict, serialization_alias="metrics")
    registered_at: str | None = Field(default=None, serialization_alias="registeredAt")
    mlflow_url: str = Field(serialization_alias="mlflowUrl")


@app.get("/status", response_model=ModelStatus, response_model_by_alias=True)
async def model_status() -> ModelStatus:
    is_trained = os.path.exists(MODEL_PATH)
    mlflow_ui_url = os.getenv("MLFLOW_UI_URL", "http://localhost:9000")

    if not is_trained:
        return ModelStatus(
            is_trained=False,
            mode="heuristic",
            mlflow_url=mlflow_ui_url,
        )

    version, stage, metrics, registered_at = None, None, {}, None
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"{MLFLOW_TRACKING_URI}/api/2.0/mlflow/registered-models/get-latest-versions",
                params={"name": MLFLOW_MODEL_NAME},
            )
            resp.raise_for_status()
            versions = resp.json().get("model_versions", [])
            if versions:
                latest = versions[0]
                version = latest.get("version")
                stage = latest.get("current_stage")
                run_id = latest.get("run_id")

                if run_id:
                    run_resp = await client.get(
                        f"{MLFLOW_TRACKING_URI}/api/2.0/mlflow/runs/get",
                        params={"run_id": run_id},
                    )
                    run_resp.raise_for_status()
                    run_data = run_resp.json().get("run", {})
                    metrics = {
                        m["key"]: m["value"]
                        for m in run_data.get("data", {}).get("metrics", [])
                    }
                    start_time_ms = run_data.get("info", {}).get("start_time")
                    if start_time_ms:
                        from datetime import datetime, timezone

                        registered_at = datetime.fromtimestamp(
                            start_time_ms / 1000, tz=timezone.utc
                        ).isoformat()
    except Exception as exc:
        logger.warning("Could not fetch MLflow model metadata: %s", exc)

    return ModelStatus(
        is_trained=True,
        mode="trained_cnn",
        version=version,
        stage=stage,
        metrics=metrics,
        registered_at=registered_at,
        mlflow_url=mlflow_ui_url,
    )


@app.get("/health")
def health():
    return {"status": "ok"}
