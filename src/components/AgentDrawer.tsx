"use client";

import { motion, AnimatePresence } from "framer-motion";
import {
  Building2,
  Home,
  Landmark,
  Scale,
  TrafficCone,
  Waves,
  Wrench,
  X,
} from "lucide-react";
import { getAgent } from "@/lib/agents";
import { MOCK_EVIDENCE } from "@/lib/mock-data";
import { CitationList } from "./CitationList";
import type { AgentId, Citation } from "@/lib/types";

const ICONS: Record<string, React.ComponentType<{ className?: string }>> = {
  "building-2": Building2,
  "traffic-cone": TrafficCone,
  waves: Waves,
  landmark: Landmark,
  scale: Scale,
  home: Home,
  wrench: Wrench,
};

interface AgentDrawerProps {
  agentId: AgentId | null;
  onClose: () => void;
  citations: Citation[];
}

export function AgentDrawer({ agentId, onClose, citations }: AgentDrawerProps) {
  const agent = agentId ? getAgent(agentId) : null;
  const evidence = agentId
    ? MOCK_EVIDENCE.find((e) => e.agentId === agentId)
    : null;
  const Icon = agent ? (ICONS[agent.icon] ?? Building2) : Building2;

  const agentCitations = evidence
    ? citations.filter((c) => evidence.citations.includes(c.id))
    : [];

  const stanceLabel =
    evidence?.stance === "for"
      ? "Supports"
      : evidence?.stance === "against"
        ? "Opposes"
        : "Neutral";

  const stanceColor =
    evidence?.stance === "for"
      ? "text-for bg-for/15"
      : evidence?.stance === "against"
        ? "text-against bg-against/15"
        : "text-neutral bg-neutral/15";

  return (
    <AnimatePresence>
      {agentId && agent && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 z-30 bg-black/30"
          />
          <motion.aside
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", damping: 28, stiffness: 320 }}
            className="absolute bottom-0 right-0 top-0 z-40 w-full max-w-[400px] overflow-y-auto border-l border-border bg-bg-panel shadow-2xl"
          >
            <div className="sticky top-0 z-10 flex items-start justify-between border-b border-border bg-bg-panel p-5">
              <div className="flex items-start gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-bg-elevated ring-1 ring-border">
                  <Icon className="h-5 w-5 text-gold" />
                </div>
                <div>
                  <h3 className="font-serif text-lg text-text-primary">
                    {agent.role}
                  </h3>
                  <p className="text-xs text-text-muted">{agent.domain}</p>
                  {evidence && (
                    <span
                      className={`mt-2 inline-block rounded-full px-2.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${stanceColor}`}
                    >
                      {stanceLabel}
                    </span>
                  )}
                </div>
              </div>
              <button
                type="button"
                onClick={onClose}
                className="rounded-lg p-1.5 text-text-muted transition hover:bg-bg-elevated"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            {evidence ? (
              <div className="space-y-5 p-5">
                <div>
                  <p className="mb-2 text-xs uppercase tracking-wider text-text-muted">
                    Summary
                  </p>
                  <p className="text-sm leading-relaxed text-text-primary">
                    {evidence.summary}
                  </p>
                </div>
                <div>
                  <p className="mb-2 text-xs uppercase tracking-wider text-text-muted">
                    Key findings
                  </p>
                  <ul className="space-y-2">
                    {evidence.findings.map((finding, i) => (
                      <li
                        key={i}
                        className="flex gap-2 text-sm leading-relaxed text-text-muted"
                      >
                        <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-gold" />
                        {finding}
                      </li>
                    ))}
                  </ul>
                </div>
                {agentCitations.length > 0 && (
                  <div>
                    <p className="mb-3 text-xs uppercase tracking-wider text-text-muted">
                      Evidence sources
                    </p>
                    <CitationList citations={agentCitations} />
                  </div>
                )}
              </div>
            ) : (
              <div className="p-5 text-sm text-text-muted">
                The Mayor orchestrates deliberation and does not submit
                independent research findings.
              </div>
            )}
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}
