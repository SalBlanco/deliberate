export type AgentId =
  | "mayor"
  | "developer"
  | "transportation"
  | "environmentalist"
  | "economist"
  | "city-attorney"
  | "resident-advocate"
  | "public-works";

export type AgentState = "idle" | "researching" | "deliberating" | "complete";

export type Stance = "for" | "against" | "neutral";

export type DeliberationPhase =
  | "idle"
  | "researching"
  | "deliberating"
  | "synthesizing"
  | "complete";

export type TradeOffSeverity = "low" | "moderate" | "high";

export type ProjectCategory = "land-use" | "transportation";

export interface Agent {
  id: AgentId;
  name: string;
  role: string;
  icon: string;
  domain: string;
}

export interface AgentActivity {
  agentId: AgentId;
  state: AgentState;
  stance?: Stance;
}

export interface Citation {
  id: number;
  title: string;
  source: string;
  url: string;
  excerpt: string;
}

export interface AgentEvidence {
  agentId: AgentId;
  stance: Stance;
  summary: string;
  findings: string[];
  citations: number[];
}

export interface TranscriptEntry {
  agentId: AgentId;
  message: string;
  timestamp: string;
}

export interface Verdict {
  question: string;
  forAgents: AgentId[];
  againstAgents: AgentId[];
  synthesis: string;
  tradeOffSeverity: TradeOffSeverity;
  citations: Citation[];
  transcript: TranscriptEntry[];
}

export interface Chat {
  id: string;
  question: string;
  summary: string;
  status: DeliberationPhase;
  projectId: string;
  createdAt: string;
}

export interface Project {
  id: string;
  title: string;
  category: ProjectCategory;
}

export interface ResourceLink {
  id: string;
  title: string;
  description: string;
  url?: string;
  type: "link" | "guide" | "corpus";
}
