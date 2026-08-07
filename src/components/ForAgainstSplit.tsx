import { getAgent } from "@/lib/agents";
import type { AgentId } from "@/lib/types";

interface ForAgainstSplitProps {
  forAgents: AgentId[];
  againstAgents: AgentId[];
  onAgentClick: (agentId: AgentId) => void;
}

function AgentChip({
  agentId,
  variant,
  onClick,
}: {
  agentId: AgentId;
  variant: "for" | "against";
  onClick: (id: AgentId) => void;
}) {
  const agent = getAgent(agentId);
  if (!agent) return null;

  return (
    <button
      type="button"
      onClick={() => onClick(agentId)}
      className={`rounded-lg px-3 py-2 text-left text-xs transition hover:ring-1 ${
        variant === "for"
          ? "bg-for/15 text-for hover:ring-for/40"
          : "bg-against/15 text-against hover:ring-against/40"
      }`}
    >
      <span className="font-medium">{agent.role}</span>
    </button>
  );
}

export function ForAgainstSplit({
  forAgents,
  againstAgents,
  onAgentClick,
}: ForAgainstSplitProps) {
  return (
    <div className="grid grid-cols-2 gap-3">
      <div className="rounded-xl border border-for/20 bg-for/5 p-4">
        <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-for">
          For
        </p>
        <div className="flex flex-col gap-2">
          {forAgents.map((id) => (
            <AgentChip
              key={id}
              agentId={id}
              variant="for"
              onClick={onAgentClick}
            />
          ))}
        </div>
      </div>
      <div className="rounded-xl border border-against/20 bg-against/5 p-4">
        <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-against">
          Against
        </p>
        <div className="flex flex-col gap-2">
          {againstAgents.map((id) => (
            <AgentChip
              key={id}
              agentId={id}
              variant="against"
              onClick={onAgentClick}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
