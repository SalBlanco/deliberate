import { MapPin } from "lucide-react";

export function Header() {
  return (
    <header className="flex h-14 shrink-0 items-center justify-between border-b border-border bg-bg-panel px-6">
      <div className="flex items-center gap-3">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gold/10 ring-1 ring-gold/30">
          <span className="font-serif text-sm font-bold text-gold">D8</span>
        </div>
        <div>
          <h1 className="font-serif text-lg font-semibold tracking-tight text-text-primary">
            Deliber8
          </h1>
          <p className="text-[10px] uppercase tracking-[0.15em] text-text-muted">
            AI Agent City Planning Committee
          </p>
        </div>
      </div>
      <div className="flex items-center gap-2 rounded-full border border-border bg-bg-elevated px-3 py-1.5">
        <MapPin className="h-3.5 w-3.5 text-gold" />
        <span className="text-xs font-medium text-text-primary">
          Hialeah, FL
        </span>
      </div>
    </header>
  );
}
