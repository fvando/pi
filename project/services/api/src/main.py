import logging
import os
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .data import DRIVERS, OCCURRENCES, ROUTES
from .seq_logging import configure_seq_logging

PERCEPTION_URL = os.getenv("PERCEPTION_URL", "http://perception:8001")
ALLOCATION_URL = os.getenv("ALLOCATION_URL", "http://allocation:8002")
EXPLANATION_URL = os.getenv("EXPLANATION_URL", "http://explanation:8003")
SEQ_URL = os.getenv("SEQ_URL", "http://seq:5341")

logging.basicConfig(level=logging.INFO)
configure_seq_logging("api")
logger = logging.getLogger("api")

app = FastAPI(title="Fleet Risk Allocation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AllocationItem(BaseModel):
    driverId: str
    routeId: str
    riskOnRoute: float


class AllocationResult(BaseModel):
    generatedAt: str
    allocations: list[AllocationItem]
    aggregateRisk: float
    explanation: str


@app.get("/drivers")
def get_drivers():
    return DRIVERS


@app.get("/routes")
def get_routes():
    return ROUTES


@app.get("/occurrences")
def get_occurrences():
    return OCCURRENCES


@app.post("/allocate", response_model=AllocationResult)
async def allocate(lang: str = Query(default="pt")) -> AllocationResult:
    """Orchestrates the three perception -> allocation -> explanation
    modules: the risk scores already known for today's drivers (produced
    beforehand by the perception service from driver images) are fed into
    the OR-Tools allocation model, whose result is then explained in
    natural language by the local LLM."""
    async with httpx.AsyncClient(timeout=150.0) as client:
        allocation_payload = {
            "drivers": [{"id": d["id"], "riskScore": d["riskScore"]} for d in DRIVERS],
            "routes": [
                {"id": r["id"], "distanceKm": r["distanceKm"], "criticality": r["criticality"]}
                for r in ROUTES
            ],
        }
        try:
            allocation_response = await client.post(f"{ALLOCATION_URL}/allocate", json=allocation_payload)
            allocation_response.raise_for_status()
            allocation_data = allocation_response.json()
        except Exception:
            logger.exception("Allocation service failed")
            raise

        explanation_payload = {
            "drivers": [
                {
                    "driverId": d["id"],
                    "name": d["name"],
                    "riskScore": d["riskScore"],
                    "mainCategory": d["mainCategory"],
                }
                for d in DRIVERS
            ],
            "routes": [
                {"routeId": r["id"], "name": r["name"], "criticality": r["criticality"]}
                for r in ROUTES
            ],
            "allocations": allocation_data["allocations"],
            "aggregateRisk": allocation_data["aggregateRisk"],
            "lang": lang,
        }
        try:
            explanation_response = await client.post(f"{EXPLANATION_URL}/explain", json=explanation_payload)
            explanation_response.raise_for_status()
            explanation_text = explanation_response.json()["explanation"]
        except Exception:
            logger.exception("Explanation service failed")
            explanation_text = (
                "Unable to generate the natural-language explanation at this time."
                if lang == "en"
                else "Não foi possível gerar a explicação em linguagem natural neste momento."
            )

    return AllocationResult(
        generatedAt=datetime.now(timezone.utc).isoformat(),
        allocations=allocation_data["allocations"],
        aggregateRisk=allocation_data["aggregateRisk"],
        explanation=explanation_text,
    )


@app.get("/model-status")
async def model_status():
    """Proxies the perception service's model status so the frontend can
    show which model is active (trained CNN vs. heuristic placeholder)
    and its MLflow registry metadata without calling the internal
    service directly."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{PERCEPTION_URL}/status")
            response.raise_for_status()
            return response.json()
    except Exception:
        logger.exception("Could not fetch model status from perception service")
        return {
            "isTrained": False,
            "mode": "unavailable",
            "version": None,
            "stage": None,
            "metrics": {},
            "registeredAt": None,
            "mlflowUrl": os.getenv("MLFLOW_UI_URL", "http://localhost:9000"),
        }


@app.get("/health")
def health():
    return {"status": "ok"}
