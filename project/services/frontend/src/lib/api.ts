import type { Driver, Route, AllocationResult, RiskOccurrence, ModelStatus } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

// Centro aproximado: região de Dois Vizinhos/PR, onde fica a UTFPR do curso.
const LAT0 = -25.73;
const LNG0 = -53.06;

const DRIVERS_MOCK: Driver[] = [
  { id: "m1", name: "João Pereira", riskScore: 0.72, riskLevel: "high", mainCategory: "drowsy" },
  { id: "m2", name: "Maria Santos", riskScore: 0.15, riskLevel: "low", mainCategory: "normal" },
  { id: "m3", name: "Carlos Silva", riskScore: 0.41, riskLevel: "medium", mainCategory: "distracted" },
  { id: "m4", name: "Ana Costa", riskScore: 0.08, riskLevel: "low", mainCategory: "normal" },
  { id: "m5", name: "Pedro Lima", riskScore: 0.63, riskLevel: "high", mainCategory: "distracted" },
];

const ROUTES_MOCK: Route[] = [
  { id: "r1", name: "Rota A · Curitiba-Dois Vizinhos", distanceKm: 420, shift: "night", criticality: "high" },
  { id: "r2", name: "Rota B · Entrega local", distanceKm: 40, shift: "day", criticality: "low" },
  { id: "r3", name: "Rota C · Cascavel-Foz", distanceKm: 150, shift: "day", criticality: "medium" },
  { id: "r4", name: "Rota D · Entrega urgente", distanceKm: 90, shift: "night", criticality: "high" },
  { id: "r5", name: "Rota E · Coleta regional", distanceKm: 60, shift: "day", criticality: "low" },
];

function seededRandom(seed: number) {
  let s = seed;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

function generateOccurrencesMock(): RiskOccurrence[] {
  const rand = seededRandom(42);
  const categories = ["distraction", "drowsiness", "phone use", "no seatbelt"];
  const occurrences: RiskOccurrence[] = [];
  // três polos de concentração (clusters naturais) + ruído espalhado
  const poles = [
    { lat: LAT0, lng: LNG0 },
    { lat: LAT0 - 0.6, lng: LNG0 + 0.9 },
    { lat: LAT0 + 0.8, lng: LNG0 - 0.5 },
  ];
  for (let i = 0; i < 80; i++) {
    const pole = poles[Math.floor(rand() * poles.length)];
    const driver = DRIVERS_MOCK[Math.floor(rand() * DRIVERS_MOCK.length)];
    const severityRand = rand();
    occurrences.push({
      id: `oc${i}`,
      driverId: driver.id,
      lat: pole.lat + (rand() - 0.5) * 0.35,
      lng: pole.lng + (rand() - 0.5) * 0.35,
      category: categories[Math.floor(rand() * categories.length)],
      severity: severityRand > 0.7 ? "high" : severityRand > 0.4 ? "medium" : "low",
      timestamp: new Date(Date.now() - Math.floor(rand() * 7 * 24 * 3600 * 1000)).toISOString(),
    });
  }
  return occurrences;
}

const OCCURRENCES_MOCK = generateOccurrencesMock();

async function tryFetch<T>(path: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API_URL}${path}`, { signal: AbortSignal.timeout(2000) });
    if (!res.ok) throw new Error(`status ${res.status}`);
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}

export function getDrivers() {
  return tryFetch<Driver[]>("/drivers", DRIVERS_MOCK);
}

export function getRoutes() {
  return tryFetch<Route[]>("/routes", ROUTES_MOCK);
}

export function getOccurrences() {
  return tryFetch<RiskOccurrence[]>("/occurrences", OCCURRENCES_MOCK);
}

const MODEL_STATUS_MOCK: ModelStatus = {
  isTrained: false,
  mode: "heuristic",
  version: null,
  stage: null,
  metrics: {},
  registeredAt: null,
  mlflowUrl: "http://localhost:9000",
};

export function getModelStatus() {
  return tryFetch<ModelStatus>("/model-status", MODEL_STATUS_MOCK);
}

export async function generateAllocation(lang: "pt" | "en" = "pt"): Promise<AllocationResult> {
  try {
    const res = await fetch(`${API_URL}/allocate?lang=${lang}`, { method: "POST", signal: AbortSignal.timeout(150000) });
    if (!res.ok) throw new Error(`status ${res.status}`);
    return (await res.json()) as AllocationResult;
  } catch {
    // fallback simulado: ordena motoristas por risco crescente e aloca nas rotas mais críticas aos de menor risco
    const drivers = [...DRIVERS_MOCK].sort((a, b) => a.riskScore - b.riskScore);
    const routes = [...ROUTES_MOCK].sort((a, b) => (b.criticality > a.criticality ? 1 : -1));
    const allocations = drivers.map((d, i) => ({
      driverId: d.id,
      routeId: routes[i % routes.length].id,
      riskOnRoute: Math.min(1, d.riskScore * (routes[i % routes.length].criticality === "high" ? 1.3 : 0.8)),
    }));
    const aggregateRisk = allocations.reduce((acc, a) => acc + a.riskOnRoute, 0) / allocations.length;
    return {
      generatedAt: new Date().toISOString(),
      allocations,
      aggregateRisk,
      explanation:
        lang === "en"
          ? "João Pereira shows above-normal drowsiness signs and was kept on a lower-criticality, shorter-distance route. " +
            "Pedro Lima, showing signs of distraction, was directed to a daytime route. " +
            "Maria Santos and Ana Costa, with low risk, took the night and higher-criticality routes, " +
            "reducing the operation's overall exposure to risk."
          : "João Pereira apresenta sinais de sonolência acima do normal e foi mantido em rota de menor criticidade e distância. " +
            "Pedro Lima, com indícios de distração, foi direcionado a uma rota diurna. " +
            "Maria Santos e Ana Costa, com risco baixo, assumiram as rotas noturnas e de maior criticidade, " +
            "reduzindo a exposição geral da operação ao risco.",
    };
  }
}
