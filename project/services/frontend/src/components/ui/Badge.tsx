import type { HTMLAttributes } from "react";
import { cn } from "../../lib/utils";
import type { RiskLevel } from "../../types";
import { useLang } from "../../lib/i18n";

const RISK_STYLE: Record<RiskLevel, string> = {
  low: "bg-good/10 text-good border-good/30",
  medium: "bg-warn/10 text-warn border-warn/30",
  high: "bg-critical/10 text-critical border-critical/30",
};

export function RiskBadge({ level, className }: { level: RiskLevel; className?: string }) {
  const { t } = useLang();
  const RISK_LABEL: Record<RiskLevel, string> = {
    low: t.riskLow,
    medium: t.riskMedium,
    high: t.riskHigh,
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium",
        RISK_STYLE[level],
        className
      )}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {RISK_LABEL[level]}
    </span>
  );
}

export function Badge({ className, ...props }: HTMLAttributes<HTMLSpanElement>) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border border-border bg-bg px-2.5 py-0.5 text-xs font-medium text-muted",
        className
      )}
      {...props}
    />
  );
}
