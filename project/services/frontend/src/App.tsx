import { useMutation, useQuery } from "@tanstack/react-query";
import { AlertTriangle, Brain, ExternalLink, MapPin, RefreshCw, ShieldCheck, Sparkles } from "lucide-react";
import { getDrivers, getOccurrences, getRoutes, getModelStatus, generateAllocation } from "./lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "./components/ui/Card";
import { RiskBadge } from "./components/ui/Badge";
import { RiskMap } from "./components/RiskMap";
import { RiskByDriverChart } from "./components/RiskChart";
import { useLang } from "./lib/i18n";
import type { Route } from "./types";

function routeLabel(routes: Route[] | undefined, id: string) {
  return routes?.find((r) => r.id === id)?.name ?? id;
}

export default function App() {
  const { lang, t, setLang } = useLang();
  const driversQuery = useQuery({ queryKey: ["drivers"], queryFn: getDrivers });
  const routesQuery = useQuery({ queryKey: ["routes"], queryFn: getRoutes });
  const occurrencesQuery = useQuery({ queryKey: ["occurrences"], queryFn: getOccurrences });
  const modelStatusQuery = useQuery({ queryKey: ["model-status"], queryFn: getModelStatus });
  const allocationMutation = useMutation({ mutationFn: () => generateAllocation(lang) });

  const drivers = driversQuery.data ?? [];
  const highRisk = drivers.filter((d) => d.riskLevel === "high").length;

  return (
    <div className="min-h-dvh bg-bg">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent/10 text-accent">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h1 className="font-display text-lg font-semibold text-ink">{t.headerTitle}</h1>
              <p className="text-xs text-muted">{t.headerSubtitle}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center rounded-md border border-border bg-bg p-0.5 text-xs font-medium">
              <button
                onClick={() => setLang("pt")}
                className={`rounded px-2 py-1 transition ${lang === "pt" ? "bg-accent text-white" : "text-muted"}`}
              >
                PT
              </button>
              <button
                onClick={() => setLang("en")}
                className={`rounded px-2 py-1 transition ${lang === "en" ? "bg-accent text-white" : "text-muted"}`}
              >
                EN
              </button>
            </div>
            <button
              onClick={() => allocationMutation.mutate()}
              disabled={allocationMutation.isPending}
              className="inline-flex items-center gap-2 rounded-md bg-accent px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:opacity-90 disabled:opacity-60"
            >
              {allocationMutation.isPending ? (
                <RefreshCw className="h-4 w-4 animate-spin" />
              ) : (
                <Sparkles className="h-4 w-4" />
              )}
              {t.generateAllocation}
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-6 py-6">
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardContent className="flex items-center justify-between pt-5">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-muted">{t.monitoredDrivers}</p>
                <p className="font-display text-2xl font-semibold text-ink tabular">{drivers.length}</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex items-center justify-between pt-5">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-muted">{t.highRiskToday}</p>
                <p className="font-display text-2xl font-semibold text-critical tabular">{highRisk}</p>
              </div>
              <AlertTriangle className="h-8 w-8 text-critical/40" />
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex items-center justify-between pt-5">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-muted">{t.occurrences7d}</p>
                <p className="font-display text-2xl font-semibold text-ink tabular">
                  {occurrencesQuery.data?.length ?? "—"}
                </p>
              </div>
              <MapPin className="h-8 w-8 text-accent/40" />
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-5">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-medium uppercase tracking-wide text-muted">{t.riskModel}</p>
                  {modelStatusQuery.isLoading && <p className="mt-1 text-sm text-muted">{t.loading}</p>}
                  {modelStatusQuery.data && (
                    <>
                      <p className="mt-1 font-display text-base font-semibold text-ink">
                        {modelStatusQuery.data.mode === "trained_cnn"
                          ? `${t.trainedCnn}${modelStatusQuery.data.version ? ` · v${modelStatusQuery.data.version}` : ""}`
                          : modelStatusQuery.data.mode === "heuristic"
                            ? t.heuristicModel
                            : t.unavailable}
                      </p>
                      {modelStatusQuery.data.mode === "heuristic" && (
                        <p className="mt-0.5 text-xs text-muted">
                          {t.waitingTraining}
                        </p>
                      )}
                      {modelStatusQuery.data.metrics &&
                        Object.keys(modelStatusQuery.data.metrics).length > 0 && (
                          <p className="mt-0.5 text-xs text-muted">
                            {Object.entries(modelStatusQuery.data.metrics)
                              .slice(0, 2)
                              .map(([k, v]) => `${k}: ${Number(v).toFixed(2)}`)
                              .join(" · ")}
                          </p>
                        )}
                    </>
                  )}
                </div>
                <Brain className="h-8 w-8 shrink-0 text-accent/40" />
              </div>
              {modelStatusQuery.data?.mlflowUrl && (
                <a
                  href={modelStatusQuery.data.mlflowUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-accent hover:underline"
                >
                  {t.viewOnMlflow} <ExternalLink className="h-3 w-3" />
                </a>
              )}
            </CardContent>
          </Card>
        </section>

        <section className="grid grid-cols-1 gap-6 lg:grid-cols-5">
          <Card className="lg:col-span-3">
            <CardHeader>
              <CardTitle>{t.occurrencesMap}</CardTitle>
            </CardHeader>
            <CardContent className="h-[420px] pt-0">
              {occurrencesQuery.isLoading && <p className="text-sm text-muted">{t.loadingMap}</p>}
              {occurrencesQuery.data && <RiskMap occurrences={occurrencesQuery.data} />}
            </CardContent>
          </Card>

          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>{t.riskByDriver}</CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              {driversQuery.isLoading && <p className="text-sm text-muted">{t.loading}</p>}
              {driversQuery.data && <RiskByDriverChart drivers={driversQuery.data} />}
            </CardContent>
          </Card>
        </section>

        <section className="grid grid-cols-1 gap-6 lg:grid-cols-5">
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>{t.drivers}</CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="divide-y divide-border">
                {drivers.map((d) => (
                  <div key={d.id} className="flex items-center justify-between py-2.5">
                    <div>
                      <p className="text-sm font-medium text-ink">{d.name}</p>
                      <p className="text-xs text-muted">{d.mainCategory}</p>
                    </div>
                    <RiskBadge level={d.riskLevel} />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card className="lg:col-span-3">
            <CardHeader>
              <CardTitle>{t.suggestedAllocation}</CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              {!allocationMutation.data && !allocationMutation.isPending && (
                <p className="text-sm text-muted">
                  {t.clickToGenerate}
                </p>
              )}
              {allocationMutation.isPending && <p className="text-sm text-muted">{t.calculating}</p>}
              {allocationMutation.data && (
                <div className="space-y-4">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="text-left text-xs uppercase tracking-wide text-muted">
                        <th className="pb-2 font-medium">{t.driverCol}</th>
                        <th className="pb-2 font-medium">{t.routeCol}</th>
                        <th className="pb-2 font-medium">{t.riskOnRouteCol}</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {allocationMutation.data.allocations.map((a) => (
                        <tr key={a.driverId}>
                          <td className="py-2 text-ink">
                            {drivers.find((d) => d.id === a.driverId)?.name ?? a.driverId}
                          </td>
                          <td className="py-2 text-ink">{routeLabel(routesQuery.data, a.routeId)}</td>
                          <td className="py-2 tabular text-ink">{Math.round(a.riskOnRoute * 100)}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  <div className="rounded-md border border-accent/20 bg-accent/5 p-4">
                    <p className="mb-1 text-xs font-medium uppercase tracking-wide text-accent">
                      {t.explanationTitle}
                    </p>
                    <p className="text-sm text-ink">{allocationMutation.data.explanation}</p>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </section>
      </main>
    </div>
  );
}
