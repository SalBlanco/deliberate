"use client";

import { ChevronDown } from "lucide-react";
import { useState } from "react";
import { getAgent } from "@/lib/agents";
import type { TranscriptEntry } from "@/lib/types";

interface TranscriptExpanderProps {
  transcript: TranscriptEntry[];
}

export function TranscriptExpander({ transcript }: TranscriptExpanderProps) {
  const [open, setOpen] = useState(false);

  return (
    <div className="rounded-xl border border-border bg-bg-elevated">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-text-primary"
      >
        View full deliberation transcript
        <ChevronDown
          className={`h-4 w-4 text-text-muted transition ${open ? "rotate-180" : ""}`}
        />
      </button>
      {open && (
        <div className="max-h-48 space-y-3 overflow-y-auto border-t border-border px-4 py-3">
          {transcript.map((entry, i) => {
            const agent = getAgent(entry.agentId);
            return (
              <div key={i} className="flex gap-3">
                <span className="shrink-0 text-[10px] text-text-muted">
                  {entry.timestamp}
                </span>
                <div>
                  <span className="text-xs font-semibold text-gold">
                    {agent?.role ?? entry.agentId}
                  </span>
                  <p className="mt-0.5 text-xs leading-relaxed text-text-muted">
                    {entry.message}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
