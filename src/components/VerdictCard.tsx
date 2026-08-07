"use client";

import { motion, AnimatePresence } from "framer-motion";
import { Copy, Download, X } from "lucide-react";
import { ForAgainstSplit } from "./ForAgainstSplit";
import { TradeOffMeter } from "./TradeOffMeter";
import { CitationList } from "./CitationList";
import { TranscriptExpander } from "./TranscriptExpander";
import type { AgentId, Verdict } from "@/lib/types";

interface VerdictCardProps {
  verdict: Verdict;
  visible: boolean;
  onDismiss: () => void;
  onAgentClick: (agentId: AgentId) => void;
}

export function VerdictCard({
  verdict,
  visible,
  onDismiss,
  onAgentClick,
}: VerdictCardProps) {
  const handleCopy = () => {
    navigator.clipboard.writeText(
      `${verdict.question}\n\n${verdict.synthesis}`,
    );
  };

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          initial={{ opacity: 0, y: 24, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 16, scale: 0.98 }}
          transition={{ duration: 0.45, ease: "easeOut" }}
          className="absolute left-1/2 top-1/2 z-20 max-h-[85vh] w-full max-w-lg -translate-x-1/2 -translate-y-[45%] overflow-y-auto px-4"
        >
          <div className="rounded-2xl border border-gold/25 bg-bg-panel/98 shadow-2xl shadow-black/50 backdrop-blur-md">
            <div className="flex items-start justify-between border-b border-border p-5">
              <div>
                <p className="text-[10px] uppercase tracking-[0.15em] text-gold-dim">
                  Committee Verdict
                </p>
                <h2 className="mt-1 font-serif text-base leading-snug text-text-primary">
                  {verdict.question}
                </h2>
              </div>
              <button
                type="button"
                onClick={onDismiss}
                className="rounded-lg p-1.5 text-text-muted transition hover:bg-bg-elevated hover:text-text-primary"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="space-y-5 p-5">
              <ForAgainstSplit
                forAgents={verdict.forAgents}
                againstAgents={verdict.againstAgents}
                onAgentClick={onAgentClick}
              />

              <div>
                <p className="mb-2 text-xs uppercase tracking-wider text-text-muted">
                  Mayor&apos;s synthesis
                </p>
                <p className="text-sm leading-relaxed text-text-primary">
                  {verdict.synthesis}
                </p>
              </div>

              <TradeOffMeter severity={verdict.tradeOffSeverity} />

              <div>
                <p className="mb-3 text-xs uppercase tracking-wider text-text-muted">
                  Sources
                </p>
                <CitationList citations={verdict.citations} />
              </div>

              <TranscriptExpander transcript={verdict.transcript} />

              <div className="flex gap-2 border-t border-border pt-4">
                <button
                  type="button"
                  onClick={handleCopy}
                  className="flex flex-1 items-center justify-center gap-2 rounded-xl border border-border py-2.5 text-xs font-medium text-text-primary transition hover:bg-bg-elevated"
                >
                  <Copy className="h-3.5 w-3.5" />
                  Copy summary
                </button>
                <button
                  type="button"
                  className="flex flex-1 items-center justify-center gap-2 rounded-xl border border-border py-2.5 text-xs font-medium text-text-primary transition hover:bg-bg-elevated"
                >
                  <Download className="h-3.5 w-3.5" />
                  Export
                </button>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
