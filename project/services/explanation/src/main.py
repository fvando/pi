import logging
import os

import httpx
from fastapi import FastAPI
from pydantic import BaseModel, Field

from .seq_logging import configure_seq_logging

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
SEQ_URL = os.getenv("SEQ_URL", "http://seq:5341")

logging.basicConfig(level=logging.INFO)
configure_seq_logging("explanation")
logger = logging.getLogger("explanation")

app = FastAPI(title="Explanation Service")


class DriverSummary(BaseModel):
    driver_id: str = Field(alias="driverId")
    name: str = Field(alias="name")
    risk_score: float = Field(alias="riskScore")
    risk_category: str = Field(alias="mainCategory")

    model_config = {"populate_by_name": True}


class RouteSummary(BaseModel):
    route_id: str = Field(alias="routeId")
    name: str = Field(alias="name")
    criticality: str = Field(alias="criticality")

    model_config = {"populate_by_name": True}


class AllocationPair(BaseModel):
    driver_id: str = Field(alias="driverId")
    route_id: str = Field(alias="routeId")
    risk_on_route: float = Field(alias="riskOnRoute")

    model_config = {"populate_by_name": True}


class ExplainRequest(BaseModel):
    drivers: list[DriverSummary] = Field(alias="drivers")
    routes: list[RouteSummary] = Field(alias="routes")
    allocations: list[AllocationPair] = Field(alias="allocations")
    aggregate_risk: float = Field(alias="aggregateRisk")
    lang: str = Field(default="pt", alias="lang")

    model_config = {"populate_by_name": True}


class ExplainResponse(BaseModel):
    explanation: str = Field(serialization_alias="explanation")


def build_prompt(req: ExplainRequest) -> str:
    drivers_by_id = {d.driver_id: d for d in req.drivers}
    routes_by_id = {r.route_id: r for r in req.routes}

    if req.lang == "en":
        lines = [
            "You are an assistant that explains, in clear and objective English, "
            "to a fleet manager, why each driver was allocated to each route in a "
            "decision-support system that combines risk perception (computer vision) "
            "with combinatorial optimization (OR-Tools). Do not invent data beyond "
            "what is provided. Be direct, in one or two flowing paragraphs, no lists.",
            "",
            f"Aggregate operation risk: {req.aggregate_risk:.2f} (0 to 1 scale).",
            "",
            "Allocations:",
        ]
        for a in req.allocations:
            driver = drivers_by_id.get(a.driver_id)
            route = routes_by_id.get(a.route_id)
            driver_desc = f"{driver.name} (category: {driver.risk_category}, score: {driver.risk_score:.2f})" if driver else a.driver_id
            route_desc = f"{route.name} (criticality: {route.criticality})" if route else a.route_id
            lines.append(f"- {driver_desc} -> {route_desc}, risk on this route: {a.risk_on_route:.2f}")

        lines.append("")
        lines.append("Explain the allocation logic (why higher-risk drivers were "
                      "directed to less critical routes, and vice versa) in natural language.")
        return "\n".join(lines)

    lines = [
        "Você é um assistente que explica, em português do Brasil, de forma clara e objetiva, "
        "para um gestor de frota, por que cada motorista foi alocado a cada rota em um sistema "
        "de apoio à decisão que combina percepção de risco (visão computacional) com otimização "
        "combinatória (OR-Tools). Não invente dados além dos fornecidos. Seja direto, em um ou "
        "dois parágrafos corridos, sem listas.",
        "",
        f"Risco agregado da operação: {req.aggregate_risk:.2f} (escala 0 a 1).",
        "",
        "Alocações:",
    ]
    for a in req.allocations:
        driver = drivers_by_id.get(a.driver_id)
        route = routes_by_id.get(a.route_id)
        driver_desc = f"{driver.name} (categoria: {driver.risk_category}, score: {driver.risk_score:.2f})" if driver else a.driver_id
        route_desc = f"{route.name} (criticidade: {route.criticality})" if route else a.route_id
        lines.append(f"- {driver_desc} -> {route_desc}, risco nessa rota: {a.risk_on_route:.2f}")

    lines.append("")
    lines.append("Explique a lógica da alocação (por que os motoristas de maior risco foram "
                  "direcionados a rotas menos críticas, e vice-versa) em linguagem natural.")
    return "\n".join(lines)


def fallback_explanation(req: ExplainRequest) -> str:
    """Used when Ollama is unavailable, so the API never breaks because the
    LLM layer is down -- it is an explanation layer, not a decision layer."""
    sorted_allocations = sorted(req.allocations, key=lambda a: a.risk_on_route, reverse=True)
    drivers_by_id = {d.driver_id: d for d in req.drivers}
    if not sorted_allocations:
        return "No allocation was generated for the requested period." if req.lang == "en" \
            else "Nenhuma alocação foi gerada para o período solicitado."

    highest = sorted_allocations[0]
    driver = drivers_by_id.get(highest.driver_id)
    name = driver.name if driver else highest.driver_id

    if req.lang == "en":
        return (
            f"The allocation prioritized reducing the operation's aggregate risk ({req.aggregate_risk:.2f}), "
            f"directing higher risk-score drivers to lower-criticality routes. "
            f"The highest residual risk fell to {name}, on route {highest.route_id}, with a risk of "
            f"{highest.risk_on_route:.2f}. (Explanation generated locally; natural-language service unavailable.)"
        )
    return (
        f"A alocação priorizou reduzir o risco agregado da operação ({req.aggregate_risk:.2f}), "
        f"direcionando motoristas com score de risco mais alto para rotas de menor criticidade. "
        f"O maior risco residual ficou com {name}, na rota {highest.route_id}, com risco de "
        f"{highest.risk_on_route:.2f}. (Explicação gerada localmente; serviço de linguagem natural indisponível.)"
    )


@app.post("/explain", response_model=ExplainResponse, response_model_by_alias=True)
async def explain(req: ExplainRequest) -> ExplainResponse:
    prompt = build_prompt(req)
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_HOST}/api/generate",
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            )
            response.raise_for_status()
            data = response.json()
            text = data.get("response", "").strip()
            if not text:
                raise ValueError("empty response from Ollama")
            return ExplainResponse(explanation=text)
    except Exception as exc:  # noqa: BLE001 -- any failure falls back gracefully
        logger.warning("Ollama unavailable, using fallback explanation: %s", exc)
        return ExplainResponse(explanation=fallback_explanation(req))


@app.get("/health")
def health():
    return {"status": "ok"}
