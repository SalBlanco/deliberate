"use client";

import type { ComponentType, CSSProperties } from "react";
import { motion } from "framer-motion";
import {
  Building2,
  Home,
  Landmark,
  Scale,
  TrafficCone,
  Waves,
  Wrench,
} from "lucide-react";
import { AGENTS, MAYOR } from "@/lib/agents";
import type { AgentActivity, AgentId } from "@/lib/types";

const ICONS: Record<
  string,
  ComponentType<{ className?: string; style?: CSSProperties }>
> = {
  "building-2": Building2,
  "traffic-cone": TrafficCone,
  waves: Waves,
  landmark: Landmark,
  scale: Scale,
  home: Home,
  wrench: Wrench,
};

interface CommitteeGraphProps {
  activities: AgentActivity[];
  activeEdges: { from: AgentId; to: AgentId }[];
  onAgentClick: (agentId: AgentId) => void;
  selectedAgentId: AgentId | null;
}

const RING_RADIUS = 38;
const CENTER = 50;

function polarToCartesian(angleDeg: number, radius: number) {
  const rad = ((angleDeg - 90) * Math.PI) / 180;
  return {
    x: CENTER + radius * Math.cos(rad),
    y: CENTER + radius * Math.sin(rad),
  };
}

function getNodePosition(index: number, total: number) {
  const angle = (360 / total) * index;
  return polarToCartesian(angle, RING_RADIUS);
}

function stateColor(state: AgentActivity["state"], stance?: string) {
  if (state === "researching" || state === "deliberating")
    return "var(--color-gold)";
  if (state === "complete") {
    if (stance === "for") return "var(--color-for)";
    if (stance === "against") return "var(--color-against)";
    return "var(--color-neutral)";
  }
  return "var(--color-neutral)";
}

export function CommitteeGraph({
  activities,
  activeEdges,
  onAgentClick,
  selectedAgentId,
}: CommitteeGraphProps) {
  const mayorActivity = activities.find((a) => a.agentId === "mayor");
  const MayorIcon = ICONS.landmark;

  return (
    <div className="committee-canvas relative h-full w-full">
      <div className="pointer-events-none absolute inset-0 committee-dotmap" aria-hidden />
      <svg
        viewBox="0 0 100 100"
        className="relative z-10 h-full w-full"
        preserveAspectRatio="xMidYMid meet"
      >
        <defs>
          <pattern
            id="committee-dotmap"
            width="3"
            height="3"
            patternUnits="userSpaceOnUse"
          >
            <circle cx="1.5" cy="1.5" r="0.22" fill="var(--color-text-muted)" opacity="0.18" />
          </pattern>
          <radialGradient id="committee-vignette" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="var(--color-bg-deep)" stopOpacity="0" />
            <stop offset="100%" stopColor="var(--color-bg-deep)" stopOpacity="0.65" />
          </radialGradient>
        </defs>

        {/* Dot field + soft edge fade within graph bounds */}
        <rect width="100" height="100" fill="url(#committee-dotmap)" />
        <rect width="100" height="100" fill="url(#committee-vignette)" />

        {/* Background ring */}
        <circle
          cx={CENTER}
          cy={CENTER}
          r={RING_RADIUS}
          fill="none"
          stroke="var(--color-border)"
          strokeWidth="0.15"
          strokeDasharray="1 1"
          opacity={0.5}
        />

        {/* Active edges */}
        {activeEdges.map((edge, i) => {
          const fromPos =
            edge.from === "mayor"
              ? { x: CENTER, y: CENTER }
              : getNodePosition(
                  AGENTS.findIndex((a) => a.id === edge.from),
                  AGENTS.length,
                );
          const toPos =
            edge.to === "mayor"
              ? { x: CENTER, y: CENTER }
              : getNodePosition(
                  AGENTS.findIndex((a) => a.id === edge.to),
                  AGENTS.length,
                );

          return (
            <motion.line
              key={`${edge.from}-${edge.to}-${i}`}
              x1={fromPos.x}
              y1={fromPos.y}
              x2={toPos.x}
              y2={toPos.y}
              stroke={
                edge.from === "mayor" || edge.to === "mayor"
                  ? "var(--color-gold)"
                  : "var(--color-against)"
              }
              strokeWidth="0.2"
              initial={{ pathLength: 0, opacity: 0 }}
              animate={{ pathLength: 1, opacity: 0.8 }}
              transition={{ duration: 0.6, ease: "easeOut" }}
            />
          );
        })}

        {/* Expert nodes */}
        {AGENTS.map((agent, index) => {
          const pos = getNodePosition(index, AGENTS.length);
          const activity = activities.find((a) => a.agentId === agent.id);
          const state = activity?.state ?? "idle";
          const Icon = ICONS[agent.icon] ?? Building2;
          const isSelected = selectedAgentId === agent.id;
          const color = stateColor(state, activity?.stance);

          return (
            <g
              key={agent.id}
              transform={`translate(${pos.x}, ${pos.y})`}
              className="cursor-pointer"
              onClick={() => onAgentClick(agent.id)}
            >
              {(state === "researching" || state === "deliberating") && (
                <motion.circle
                  r="4.5"
                  fill="none"
                  stroke={color}
                  strokeWidth="0.15"
                  initial={{ scale: 0.8, opacity: 0.6 }}
                  animate={{ scale: 1.4, opacity: 0 }}
                  transition={{ duration: 1.5, repeat: Infinity }}
                />
              )}
              <circle
                r="3.2"
                fill="var(--color-bg-elevated)"
                stroke={isSelected ? "var(--color-gold)" : color}
                strokeWidth={isSelected ? "0.25" : "0.15"}
              />
              <foreignObject x="-1.8" y="-1.8" width="3.6" height="3.6">
                <div className="flex h-full w-full items-center justify-center">
                  <Icon
                    className="h-[2px] w-[2px] text-text-primary"
                    style={{ width: 8, height: 8, color }}
                  />
                </div>
              </foreignObject>
              <text
                y="5.5"
                textAnchor="middle"
                fill="var(--color-text-muted)"
                fontSize="1.8"
                fontFamily="Calibri, Segoe UI, Candara, sans-serif"
                className="select-none"
                style={{ textTransform: "uppercase" }}
              >
                {agent.role.split(" ")[0].toUpperCase()}
              </text>
            </g>
          );
        })}

        {/* Mayor (center) */}
        <g
          transform={`translate(${CENTER}, ${CENTER})`}
          className="cursor-pointer"
          onClick={() => onAgentClick("mayor")}
        >
          {(mayorActivity?.state === "researching" ||
            mayorActivity?.state === "deliberating") && (
            <motion.circle
              r="5.5"
              fill="none"
              stroke="var(--color-gold)"
              strokeWidth="0.2"
              initial={{ scale: 0.9, opacity: 0.8 }}
              animate={{ scale: 1.5, opacity: 0 }}
              transition={{ duration: 2, repeat: Infinity }}
            />
          )}
          <circle
            r="4.5"
            fill="var(--color-bg-panel)"
            stroke="var(--color-gold)"
            strokeWidth="0.25"
          />
          <foreignObject x="-2.2" y="-2.2" width="4.4" height="4.4">
            <div className="flex h-full w-full items-center justify-center">
              <MayorIcon
                style={{ width: 12, height: 12, color: "var(--color-gold)" }}
              />
            </div>
          </foreignObject>
          <text
            y="7.5"
            textAnchor="middle"
            fill="var(--color-gold)"
            fontSize="2"
            fontWeight="600"
            fontFamily="Calibri, Segoe UI, Candara, sans-serif"
            className="select-none"
          >
            MAYOR
          </text>
        </g>
      </svg>
    </div>
  );
}

export { MAYOR, AGENTS };
