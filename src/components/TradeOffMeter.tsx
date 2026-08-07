import type { TradeOffSeverity } from "@/lib/types";

const LABELS: Record<TradeOffSeverity, string> = {
  low: "Low tension",
  moderate: "Moderate tension",
  high: "High tension",
};

const COLORS: Record<TradeOffSeverity, string> = {
  low: "bg-for",
  moderate: "bg-gold",
  high: "bg-against",
};

const WIDTH: Record<TradeOffSeverity, string> = {
  low: "w-1/3",
  moderate: "w-2/3",
  high: "w-full",
};

export function TradeOffMeter({
  severity,
}: {
  severity: TradeOffSeverity;
}) {
  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between">
        <span className="text-xs uppercase tracking-wider text-text-muted">
          Trade-off severity
        </span>
        <span className="text-xs font-medium text-text-primary">
          {LABELS[severity]}
        </span>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-bg-elevated">
        <div
          className={`h-full rounded-full transition-all duration-700 ${COLORS[severity]} ${WIDTH[severity]}`}
        />
      </div>
    </div>
  );
}
