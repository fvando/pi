import logging
import os

from fastapi import FastAPI
from pydantic import BaseModel, Field
from ortools.sat.python import cp_model

from .seq_logging import configure_seq_logging

SEQ_URL = os.getenv("SEQ_URL", "http://seq:5341")

logging.basicConfig(level=logging.INFO)
configure_seq_logging("allocation")
logger = logging.getLogger("allocation")

app = FastAPI(title="Allocation Service")


class Driver(BaseModel):
    id: str
    risk_score: float = Field(alias="riskScore")

    model_config = {"populate_by_name": True}


class Route(BaseModel):
    id: str
    distance_km: float = Field(alias="distanceKm")
    criticality: str = Field(alias="criticality")  # "low" | "medium" | "high"

    model_config = {"populate_by_name": True}


class AllocationRequest(BaseModel):
    drivers: list[Driver] = Field(alias="drivers")
    routes: list[Route] = Field(alias="routes")

    model_config = {"populate_by_name": True}


class AllocationItem(BaseModel):
    driver_id: str = Field(serialization_alias="driverId")
    route_id: str = Field(serialization_alias="routeId")
    risk_on_route: float = Field(serialization_alias="riskOnRoute")


class AllocationResponse(BaseModel):
    allocations: list[AllocationItem] = Field(serialization_alias="allocations")
    aggregate_risk: float = Field(serialization_alias="aggregateRisk")


CRITICALITY_WEIGHT = {"low": 1.0, "medium": 1.6, "high": 2.4}


def risk_on_route(risk_score: float, route: Route) -> float:
    weight = CRITICALITY_WEIGHT.get(route.criticality, 1.0)
    distance_norm = min(route.distance_km / 500.0, 1.0)
    risk = risk_score * weight * (0.6 + 0.4 * distance_norm)
    return min(risk, 1.0)


def solve_allocation(drivers: list[Driver], routes: list[Route]) -> AllocationResponse:
    """Solves the driver-to-route assignment problem minimizing the fleet's
    aggregate risk via CP-SAT (OR-Tools). Each driver is assigned to exactly
    one route and each route receives at most one driver."""
    n_drivers = len(drivers)
    n_routes = len(routes)
    if n_drivers == 0 or n_routes == 0:
        return AllocationResponse(allocations=[], aggregate_risk=0.0)

    model = cp_model.CpModel()
    scale = 1000  # CP-SAT works with integers
    cost = [
        [round(risk_on_route(d.risk_score, r) * scale) for r in routes]
        for d in drivers
    ]

    x = {
        (i, j): model.NewBoolVar(f"x_{i}_{j}")
        for i in range(n_drivers)
        for j in range(n_routes)
    }

    # each driver gets exactly one route
    for i in range(n_drivers):
        model.Add(sum(x[i, j] for j in range(n_routes)) == 1)

    # each route gets at most one driver
    for j in range(n_routes):
        model.Add(sum(x[i, j] for i in range(n_drivers)) <= 1)

    # if there are more drivers than routes, this becomes infeasible: the
    # caller is expected to ensure n_routes >= n_drivers for the given day.

    model.Minimize(sum(cost[i][j] * x[i, j] for i in range(n_drivers) for j in range(n_routes)))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5.0
    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        logger.warning("CP-SAT found no feasible solution (status=%s)", status)
        return AllocationResponse(allocations=[], aggregate_risk=0.0)

    allocations = []
    for i in range(n_drivers):
        for j in range(n_routes):
            if solver.Value(x[i, j]) == 1:
                risk = risk_on_route(drivers[i].risk_score, routes[j])
                allocations.append(
                    AllocationItem(driver_id=drivers[i].id, route_id=routes[j].id, risk_on_route=risk)
                )
                break

    aggregate_risk = sum(a.risk_on_route for a in allocations) / len(allocations) if allocations else 0.0
    logger.info(
        "Allocation solved: %d drivers, %d routes, aggregate risk=%.3f",
        n_drivers, n_routes, aggregate_risk,
    )

    return AllocationResponse(allocations=allocations, aggregate_risk=aggregate_risk)


@app.post("/allocate", response_model=AllocationResponse, response_model_by_alias=True)
def allocate(req: AllocationRequest) -> AllocationResponse:
    return solve_allocation(req.drivers, req.routes)


@app.get("/health")
def health():
    return {"status": "ok"}
