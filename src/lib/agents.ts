import type { Agent } from "./types";

export const AGENTS: Agent[] = [
  {
    id: "developer",
    name: "Developer",
    role: "Developer",
    icon: "building-2",
    domain: "Zoning, land use, parcels, construction feasibility",
  },
  {
    id: "transportation",
    name: "Transportation",
    role: "Transportation",
    icon: "traffic-cone",
    domain: "Traffic, transit, parking, road capacity",
  },
  {
    id: "environmentalist",
    name: "Environmentalist",
    role: "Environmentalist",
    icon: "waves",
    domain: "Flood zones, elevation, drainage, heat, green space",
  },
  {
    id: "economist",
    name: "Economist",
    role: "Economist",
    icon: "landmark",
    domain: "Budget, revenue, millage, jobs, fiscal impact",
  },
  {
    id: "city-attorney",
    name: "City Attorney",
    role: "City Attorney",
    icon: "scale",
    domain: "Code compliance, comp plan, statutory limits",
  },
  {
    id: "resident-advocate",
    name: "Resident Advocate",
    role: "Resident Advocate",
    icon: "home",
    domain: "Displacement, affordability, access, equity",
  },
  {
    id: "public-works",
    name: "Public Works",
    role: "Public Works",
    icon: "wrench",
    domain: "Water, sewer, stormwater, solid waste capacity",
  },
];

export const MAYOR: Agent = {
  id: "mayor",
  name: "Mayor",
  role: "Mayor",
  icon: "landmark",
  domain: "Orchestrates research, deliberation, and synthesis",
};

export function getAgent(id: string): Agent | undefined {
  if (id === "mayor") return MAYOR;
  return AGENTS.find((a) => a.id === id);
}
