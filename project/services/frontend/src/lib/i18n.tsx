import { createContext, useContext, useState, type ReactNode } from "react";

export type Lang = "pt" | "en";

const STRINGS = {
  pt: {
    headerTitle: "Painel de Alocação de Frota",
    headerSubtitle: "Percepção de risco + otimização + explicação",
    generateAllocation: "Gerar alocação do dia",
    monitoredDrivers: "Motoristas monitorados",
    highRiskToday: "Risco alto (hoje)",
    occurrences7d: "Ocorrências (7 dias)",
    riskModel: "Modelo de risco (percepção)",
    loading: "Carregando…",
    trainedCnn: "CNN treinada",
    heuristicModel: "Heurística provisória",
    unavailable: "Indisponível",
    waitingTraining: "Aguardando treinamento da CNN (ver MLflow)",
    viewOnMlflow: "Ver no MLflow",
    occurrencesMap: "Mapa de ocorrências de risco",
    loadingMap: "Carregando mapa…",
    riskByDriver: "Score de risco por motorista",
    drivers: "Motoristas",
    suggestedAllocation: "Alocação sugerida",
    clickToGenerate:
      'Clique em "Gerar alocação do dia" para combinar o risco estimado por motorista com as rotas disponíveis e obter uma explicação em linguagem natural.',
    calculating: "Calculando alocação ótima…",
    driverCol: "Motorista",
    routeCol: "Rota",
    riskOnRouteCol: "Risco na rota",
    explanationTitle: "Explicação (gerada via LLM local)",
    riskLow: "Risco baixo",
    riskMedium: "Risco médio",
    riskHigh: "Risco alto",
    riskScoreTooltip: "Score de risco",
    severity: "Severidade",
    driver: "Motorista",
    locale: "pt-BR",
  },
  en: {
    headerTitle: "Fleet Allocation Panel",
    headerSubtitle: "Risk perception + optimization + explanation",
    generateAllocation: "Generate today's allocation",
    monitoredDrivers: "Monitored drivers",
    highRiskToday: "High risk (today)",
    occurrences7d: "Occurrences (7 days)",
    riskModel: "Risk model (perception)",
    loading: "Loading…",
    trainedCnn: "Trained CNN",
    heuristicModel: "Provisional heuristic",
    unavailable: "Unavailable",
    waitingTraining: "Waiting for CNN training (see MLflow)",
    viewOnMlflow: "View on MLflow",
    occurrencesMap: "Risk occurrences map",
    loadingMap: "Loading map…",
    riskByDriver: "Risk score by driver",
    drivers: "Drivers",
    suggestedAllocation: "Suggested allocation",
    clickToGenerate:
      'Click "Generate today\'s allocation" to combine each driver\'s estimated risk with the available routes and get a natural-language explanation.',
    calculating: "Calculating optimal allocation…",
    driverCol: "Driver",
    routeCol: "Route",
    riskOnRouteCol: "Risk on route",
    explanationTitle: "Explanation (generated via local LLM)",
    riskLow: "Low risk",
    riskMedium: "Medium risk",
    riskHigh: "High risk",
    riskScoreTooltip: "Risk score",
    severity: "Severity",
    driver: "Driver",
    locale: "en-US",
  },
} as const;

export type Dict = Record<keyof (typeof STRINGS)["pt"], string>;

const LangContext = createContext<{ lang: Lang; t: Dict; setLang: (l: Lang) => void }>({
  lang: "pt",
  t: STRINGS.pt,
  setLang: () => {},
});

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<Lang>("pt");
  return (
    <LangContext.Provider value={{ lang, t: STRINGS[lang], setLang }}>
      {children}
    </LangContext.Provider>
  );
}

export function useLang() {
  return useContext(LangContext);
}
