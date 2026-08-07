"use client";

import { useState } from "react";
import { Header } from "./Header";
import { SidebarAccordion } from "./SidebarAccordion";
import { CommitteeGraph } from "./CommitteeGraph";
import { DemoPromptCard } from "./DemoPromptCard";
import { QuestionOverlay, QuestionInputBar } from "./QuestionInput";
import { VerdictCard } from "./VerdictCard";
import { AgentDrawer } from "./AgentDrawer";
import { useDeliberation } from "@/hooks/useDeliberation";
import { DEMO_QUESTION } from "@/lib/mock-data";
import type { AgentId } from "@/lib/types";

export function DeliberationApp() {
  const {
    phase,
    activities,
    activeEdges,
    verdict,
    progress,
    startDeliberation,
    reset,
  } = useDeliberation();

  const [hasStarted, setHasStarted] = useState(false);
  const [showOverlay, setShowOverlay] = useState(false);
  const [verdictVisible, setVerdictVisible] = useState(true);
  const [selectedAgentId, setSelectedAgentId] = useState<AgentId | null>(null);

  const isIdle = phase === "idle";
  const isRunning =
    phase === "researching" ||
    phase === "deliberating" ||
    phase === "synthesizing";
  const isComplete = phase === "complete" && verdict;

  const handleSubmit = (question: string) => {
    setHasStarted(true);
    setShowOverlay(false);
    setVerdictVisible(true);
    setSelectedAgentId(null);
    startDeliberation(question);
  };

  const handleTryDemo = () => handleSubmit(DEMO_QUESTION);

  const handleNewChat = () => {
    reset();
    setHasStarted(false);
    setShowOverlay(true);
    setVerdictVisible(true);
    setSelectedAgentId(null);
  };

  const phaseLabel =
    phase === "researching"
      ? "Experts researching…"
      : phase === "deliberating"
        ? "Committee deliberating…"
        : phase === "synthesizing"
          ? "Mayor synthesizing…"
          : null;

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-bg-deep">
      <Header />
      <div className="flex min-h-0 flex-1">
        <SidebarAccordion
          phase={phase}
          onSelectChat={handleSubmit}
          onNewChat={handleNewChat}
        />

        <main className="relative min-w-0 flex-1">
          {/* Canvas */}
          <div className="absolute inset-0 pb-20">
            <CommitteeGraph
              activities={activities}
              activeEdges={activeEdges}
              onAgentClick={(id) => setSelectedAgentId(id)}
              selectedAgentId={selectedAgentId}
            />
          </div>

          {/* Demo card on first load */}
          {isIdle && !hasStarted && (
            <DemoPromptCard onTryDemo={handleTryDemo} />
          )}

          {/* Status bar during deliberation */}
          {isRunning && (
            <div className="absolute left-1/2 top-4 z-10 -translate-x-1/2">
              <div className="rounded-full border border-border bg-bg-panel/90 px-4 py-2 backdrop-blur-md">
                <div className="flex items-center gap-3">
                  <div className="h-1.5 w-24 overflow-hidden rounded-full bg-bg-elevated">
                    <div
                      className="h-full rounded-full bg-gold transition-all duration-500"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                  <span className="text-xs text-text-muted">{phaseLabel}</span>
                </div>
              </div>
            </div>
          )}

          {/* Re-open verdict chip */}
          {isComplete && !verdictVisible && (
            <button
              type="button"
              onClick={() => setVerdictVisible(true)}
              className="absolute left-1/2 top-4 z-10 -translate-x-1/2 rounded-full border border-gold/40 bg-bg-panel px-4 py-2 text-xs font-medium text-gold transition hover:bg-bg-elevated"
            >
              View verdict
            </button>
          )}

          {/* Verdict card */}
          {isComplete && verdict && (
            <VerdictCard
              verdict={verdict}
              visible={verdictVisible}
              onDismiss={() => setVerdictVisible(false)}
              onAgentClick={(id) => setSelectedAgentId(id)}
            />
          )}

          {/* Question overlay (new chat) */}
          <QuestionOverlay visible={showOverlay} onSubmit={handleSubmit} />

          {/* Bottom input after first ask */}
          <QuestionInputBar
            visible={hasStarted && !showOverlay}
            onSubmit={handleSubmit}
            disabled={isRunning}
          />

          {/* Agent evidence drawer */}
          <AgentDrawer
            agentId={selectedAgentId}
            onClose={() => setSelectedAgentId(null)}
            citations={verdict?.citations ?? []}
          />
        </main>
      </div>
    </div>
  );
}
