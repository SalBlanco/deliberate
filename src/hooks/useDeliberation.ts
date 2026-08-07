"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { MOCK_EVIDENCE, MOCK_VERDICT } from "@/lib/mock-data";
import type {
  AgentActivity,
  AgentId,
  DeliberationPhase,
  Verdict,
} from "@/lib/types";
import { AGENTS } from "@/lib/agents";

const EXPERT_IDS = AGENTS.map((a) => a.id);

const INITIAL_ACTIVITIES: AgentActivity[] = [
  { agentId: "mayor", state: "idle" },
  ...EXPERT_IDS.map((id) => ({ agentId: id, state: "idle" as const })),
];

const RESEARCH_ORDER: AgentId[] = [
  "developer",
  "environmentalist",
  "economist",
  "transportation",
  "city-attorney",
  "resident-advocate",
  "public-works",
];

export function useDeliberation() {
  const [phase, setPhase] = useState<DeliberationPhase>("idle");
  const [activities, setActivities] =
    useState<AgentActivity[]>(INITIAL_ACTIVITIES);
  const [activeEdges, setActiveEdges] = useState<
    { from: AgentId; to: AgentId }[]
  >([]);
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [question, setQuestion] = useState<string>("");
  const [progress, setProgress] = useState(0);
  const timersRef = useRef<ReturnType<typeof setTimeout>[]>([]);

  const clearTimers = useCallback(() => {
    timersRef.current.forEach(clearTimeout);
    timersRef.current = [];
  }, []);

  const schedule = useCallback((fn: () => void, ms: number) => {
    const id = setTimeout(fn, ms);
    timersRef.current.push(id);
  }, []);

  const reset = useCallback(() => {
    clearTimers();
    setPhase("idle");
    setActivities(INITIAL_ACTIVITIES);
    setActiveEdges([]);
    setVerdict(null);
    setProgress(0);
  }, [clearTimers]);

  const startDeliberation = useCallback(
    (q: string) => {
      clearTimers();
      setQuestion(q);
      setVerdict(null);
      setPhase("researching");
      setProgress(0);
      setActivities(
        INITIAL_ACTIVITIES.map((a) =>
          a.agentId === "mayor"
            ? { ...a, state: "researching" }
            : { ...a, state: "idle" },
        ),
      );
      setActiveEdges([]);

      RESEARCH_ORDER.forEach((agentId, index) => {
        schedule(() => {
          setActiveEdges([{ from: "mayor", to: agentId }]);
          setActivities((prev) =>
            prev.map((a) =>
              a.agentId === agentId ? { ...a, state: "researching" } : a,
            ),
          );
          setProgress(Math.round(((index + 0.5) / RESEARCH_ORDER.length) * 50));
        }, index * 1200);

        schedule(() => {
          const evidence = MOCK_EVIDENCE.find((e) => e.agentId === agentId);
          setActivities((prev) =>
            prev.map((a) =>
              a.agentId === agentId
                ? {
                    ...a,
                    state: "complete",
                    stance: evidence?.stance,
                  }
                : a,
            ),
          );
          setActiveEdges([]);
          setProgress(Math.round(((index + 1) / RESEARCH_ORDER.length) * 50));
        }, index * 1200 + 900);
      });

      const deliberationStart = RESEARCH_ORDER.length * 1200 + 600;
      schedule(() => {
        setPhase("deliberating");
        setActivities((prev) =>
          prev.map((a) =>
            a.agentId !== "mayor" && a.state === "complete"
              ? { ...a, state: "deliberating" }
              : a,
          ),
        );
        setActiveEdges([
          { from: "environmentalist", to: "developer" },
          { from: "resident-advocate", to: "economist" },
          { from: "city-attorney", to: "developer" },
        ]);
        setProgress(65);
      }, deliberationStart);

      schedule(() => {
        setPhase("synthesizing");
        setActivities((prev) =>
          prev.map((a) => {
            if (a.agentId === "mayor") return { ...a, state: "researching" };
            if (a.state === "deliberating")
              return { ...a, state: "complete" };
            return a;
          }),
        );
        setActiveEdges(
          EXPERT_IDS.map((id) => ({ from: id, to: "mayor" as AgentId })),
        );
        setProgress(85);
      }, deliberationStart + 2500);

      schedule(() => {
        setPhase("complete");
        setActivities((prev) =>
          prev.map((a) => ({ ...a, state: "complete" as const })),
        );
        setActiveEdges([]);
        setVerdict({ ...MOCK_VERDICT, question: q });
        setProgress(100);
      }, deliberationStart + 4500);
    },
    [clearTimers, schedule],
  );

  useEffect(() => () => clearTimers(), [clearTimers]);

  return {
    phase,
    activities,
    activeEdges,
    verdict,
    question,
    progress,
    startDeliberation,
    reset,
  };
}
