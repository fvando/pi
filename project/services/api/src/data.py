"""Static seed data for drivers, routes and risk occurrences, mirroring the
mock data used in the frontend (src/lib/api.ts) so both sides demo the same
scenario. In a production system this would come from a database/fleet
management system instead of being hardcoded here."""
import random
from datetime import datetime, timedelta, timezone

LAT0 = -25.73
LNG0 = -53.06

DRIVERS = [
    {"id": "m1", "name": "João Pereira", "riskScore": 0.72, "riskLevel": "high", "mainCategory": "drowsy"},
    {"id": "m2", "name": "Maria Santos", "riskScore": 0.15, "riskLevel": "low", "mainCategory": "normal"},
    {"id": "m3", "name": "Carlos Silva", "riskScore": 0.41, "riskLevel": "medium", "mainCategory": "distracted"},
    {"id": "m4", "name": "Ana Costa", "riskScore": 0.08, "riskLevel": "low", "mainCategory": "normal"},
    {"id": "m5", "name": "Pedro Lima", "riskScore": 0.63, "riskLevel": "high", "mainCategory": "distracted"},
]

ROUTES = [
    {"id": "r1", "name": "Rota A · Curitiba-Dois Vizinhos", "distanceKm": 420, "shift": "night", "criticality": "high"},
    {"id": "r2", "name": "Rota B · Entrega local", "distanceKm": 40, "shift": "day", "criticality": "low"},
    {"id": "r3", "name": "Rota C · Cascavel-Foz", "distanceKm": 150, "shift": "day", "criticality": "medium"},
    {"id": "r4", "name": "Rota D · Entrega urgente", "distanceKm": 90, "shift": "night", "criticality": "high"},
    {"id": "r5", "name": "Rota E · Coleta regional", "distanceKm": 60, "shift": "day", "criticality": "low"},
]


def generate_occurrences(seed: int = 42, count: int = 80) -> list[dict]:
    rand = random.Random(seed)
    categories = ["distraction", "drowsiness", "phone use", "no seatbelt"]
    poles = [
        {"lat": LAT0, "lng": LNG0},
        {"lat": LAT0 - 0.6, "lng": LNG0 + 0.9},
        {"lat": LAT0 + 0.8, "lng": LNG0 - 0.5},
    ]
    occurrences = []
    for i in range(count):
        pole = rand.choice(poles)
        driver = rand.choice(DRIVERS)
        severity_rand = rand.random()
        severity = "high" if severity_rand > 0.7 else "medium" if severity_rand > 0.4 else "low"
        occurrences.append({
            "id": f"oc{i}",
            "driverId": driver["id"],
            "lat": pole["lat"] + (rand.random() - 0.5) * 0.35,
            "lng": pole["lng"] + (rand.random() - 0.5) * 0.35,
            "category": rand.choice(categories),
            "severity": severity,
            "timestamp": (datetime.now(timezone.utc) - timedelta(seconds=rand.random() * 7 * 24 * 3600)).isoformat(),
        })
    return occurrences


OCCURRENCES = generate_occurrences()
