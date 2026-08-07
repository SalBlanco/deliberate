import { MapPin } from "lucide-react";

export function Header() {
  return (
    <header className="flex h-14 shrink-0 items-center justify-between border-b border-gold/25 bg-bg-panel px-6">
      <div className="flex items-center gap-3">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gold/10 ring-1 ring-gold/40">
          <span className="text-sm font-bold text-gold">D8</span>
        </div>
        <div>
          <h1 className="text-lg font-semibold tracking-wide text-gold">
            Deliber8
          </h1>
          <p className="text-[10px] tracking-[0.15em] text-text-muted">
            AI Agent City Planning Committee
          </p>
        </div>
      </div>
      <div className="flex items-center gap-2 rounded-full border border-gold/30 bg-bg-elevated px-3 py-1.5">
        <MapPin className="h-3.5 w-3.5 text-gold" />
        <span className="text-xs font-medium text-text-primary">
          Hialeah, FL
        </span>
      </div>
    </header>
  );
}
