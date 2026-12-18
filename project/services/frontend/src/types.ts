export type RiskLevel = "low" | "medium" | "high";

export interface Driver {
  id: string;
  name: string;
  riskScore: number; // 0 to 1
  riskLevel: RiskLevel;
  mainCategory: string; // e.g. "normal", "distracted", "drowsy"
}

export interface Route {
  id: string;
  name: string;
  distanceKm: number;
  shift: "day" | "night";
  criticality: "low" | "medium" | "high";
}

export interface Allocation {
  driverId: string;
  routeId: string;
  riskOnRoute: number;
}

export interface RiskOccurrence {
  id: string;
  driverId: string;
  lat: number;
  lng: number;
  category: string; // e.g. "distraction", "drowsiness"
  severity: RiskLevel;
  timestamp: string;
}

export interface AllocationResult {
  generatedAt: string;
  allocations: Allocation[];
  aggregateRisk: number;
  explanation: string;
}

export interface ModelStatus {
  isTrained: boolean;
  mode: "heuristic" | "trained_cnn" | "unavailable";
  version: string | null;
  stage: string | null;
  metrics: Record<string, string>;
  registeredAt: string | null;
  mlflowUrl: string;
}
