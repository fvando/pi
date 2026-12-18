import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { Driver, RiskLevel } from "../types";
import { useLang } from "../lib/i18n";

const COLOR: Record<RiskLevel, string> = {
  low: "#168254",
  medium: "#b47621",
  high: "#be3636",
};

export function RiskByDriverChart({ drivers }: { drivers: Driver[] }) {
  const { t } = useLang();
  const data = [...drivers]
    .sort((a, b) => b.riskScore - a.riskScore)
    .map((d) => ({ name: d.name.split(" ")[0], score: Math.round(d.riskScore * 100), level: d.riskLevel }));

  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgb(226 232 240)" vertical={false} />
        <XAxis dataKey="name" tick={{ fontSize: 12, fill: "rgb(100 116 139)" }} axisLine={false} tickLine={false} />
        <YAxis
          tick={{ fontSize: 12, fill: "rgb(100 116 139)" }}
          axisLine={false}
          tickLine={false}
          unit="%"
        />
        <Tooltip
          formatter={(value: number) => [`${value}%`, t.riskScoreTooltip]}
          contentStyle={{ borderRadius: 8, borderColor: "rgb(226 232 240)", fontSize: 13 }}
        />
        <Bar dataKey="score" radius={[6, 6, 0, 0]}>
          {data.map((d) => (
            <Cell key={d.name} fill={COLOR[d.level]} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
