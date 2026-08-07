import type {
  AgentEvidence,
  Chat,
  Citation,
  Project,
  ResourceLink,
  Verdict,
} from "./types";

export const DEMO_QUESTION =
  "What can be developed on the vacant parcel at 1234 W 49th St, Hialeah?";

export const EXAMPLE_PROMPTS = [
  DEMO_QUESTION,
  "Which intersections along Okeechobee Rd need retiming for peak-hour congestion?",
  "How would a mixed-use project affect stormwater capacity in this flood zone?",
];

export const MOCK_PROJECTS: Project[] = [
  {
    id: "p1",
    title: "Vacant parcel — W 49th St",
    category: "land-use",
  },
  {
    id: "p2",
    title: "Okeechobee Rd retiming study",
    category: "transportation",
  },
  {
    id: "p3",
    title: "Palm Ave corridor redevelopment",
    category: "land-use",
  },
];

export const MOCK_CHATS: Chat[] = [
  {
    id: "c1",
    question: DEMO_QUESTION,
    summary:
      "Mixed-use feasible with conditions; flood mitigation and affordability trade-offs remain.",
    status: "complete",
    projectId: "p1",
    createdAt: "2026-08-06T14:30:00Z",
  },
  {
    id: "c2",
    question: "Should Palm Ave allow increased FAR near the transit corridor?",
    summary:
      "Density supported fiscally but raises displacement risk without affordability tools.",
    status: "complete",
    projectId: "p3",
    createdAt: "2026-08-05T10:15:00Z",
  },
];

export const MOCK_CITATIONS: Citation[] = [
  {
    id: 1,
    title: "Hialeah Zoning Code — Section 78-142 (C-2 District)",
    source: "City of Hialeah Municipal Code",
    url: "https://library.municode.com/fl/hialeah",
    excerpt:
      "C-2 General Commercial permits retail, office, and mixed-use up to 4 stories with parking ratios of 1 space per 300 sq ft.",
  },
  {
    id: 2,
    title: "FEMA Flood Map — Panel 12086C0280G",
    source: "FEMA / Miami-Dade GIS",
    url: "https://www.miamidade.gov/global/gis/gis.page",
    excerpt:
      "Parcel lies within Zone AE with base flood elevation of 8 ft NGVD. Development requires elevation certificate and stormwater management plan.",
  },
  {
    id: 3,
    title: "FY2025 Adopted Budget — Capital Improvements",
    source: "City of Hialeah Audited Budget",
    url: "https://www.hialeahfl.gov",
    excerpt:
      "Stormwater CIP allocation of $4.2M for NW basin; no dedicated funding for W 49th St corridor in current cycle.",
  },
  {
    id: 4,
    title: "ACS 2023 — Census Tract 103.02 Demographics",
    source: "U.S. Census Bureau",
    url: "https://data.census.gov",
    excerpt:
      "Median household income $41,200; 68% renter-occupied; 22% cost-burdened households (>30% income on housing).",
  },
  {
    id: 5,
    title: "Comprehensive Plan — Future Land Use Map",
    source: "City of Hialeah Planning Dept",
    url: "https://www.hialeahfl.gov",
    excerpt:
      "Site designated Commercial Corridor with compatible mixed-use transitions to adjacent residential.",
  },
];

export const MOCK_EVIDENCE: AgentEvidence[] = [
  {
    agentId: "developer",
    stance: "for",
    summary: "Parcel supports C-2 mixed-use with 3–4 story envelope.",
    findings: [
      "Lot size 0.8 acres meets minimum for structured parking mixed-use.",
      "Adjacent C-2 zoning allows retail ground floor with residential above.",
      "Setback requirements satisfied with standard site plan.",
    ],
    citations: [1, 5],
  },
  {
    agentId: "transportation",
    stance: "for",
    summary: "Trip generation manageable with shared parking and transit proximity.",
    findings: [
      "Metrobus Route 37 within 400 ft reduces single-occupancy demand.",
      "Left-turn lane on W 49th St can accommodate added PM peak trips.",
    ],
    citations: [1],
  },
  {
    agentId: "environmentalist",
    stance: "against",
    summary: "Zone AE flood risk requires significant mitigation before density increase.",
    findings: [
      "Impervious surface increase limited to 65% without off-site mitigation.",
      "No green space dedication in current code for parcels under 1 acre.",
      "Heat island effect from added hardscape in already underserved canopy area.",
    ],
    citations: [2],
  },
  {
    agentId: "economist",
    stance: "for",
    summary: "Project generates net positive fiscal impact over 10-year horizon.",
    findings: [
      "Estimated annual tax increment: $48,000 at full buildout.",
      "12–18 permanent jobs plus construction employment.",
      "No general fund subsidy required if impact fees collected upfront.",
    ],
    citations: [3, 4],
  },
  {
    agentId: "city-attorney",
    stance: "against",
    summary: "Conditional use may be required; comp plan consistency review needed.",
    findings: [
      "Residential component above 3 stories triggers design review board.",
      "Affordable housing set-aside not mandatory but policy-aligned if included.",
      "Statutory notice requirements for adjacent property owners apply.",
    ],
    citations: [1, 5],
  },
  {
    agentId: "resident-advocate",
    stance: "against",
    summary: "Market-rate development risks displacement without affordability requirements.",
    findings: [
      "68% renter households vulnerable to indirect displacement from area investment.",
      "No inclusionary zoning mandate in current Hialeah code for this district.",
      "Transit access benefits high-income newcomers more than existing residents without fare subsidies.",
    ],
    citations: [4],
  },
  {
    agentId: "public-works",
    stance: "neutral",
    summary: "Utilities adequate; stormwater capacity is the binding constraint.",
    findings: [
      "Water main (8-inch) and sewer lateral capacity confirmed for projected load.",
      "Stormwater outfall undersized for additional impervious cover without detention.",
      "Solid waste collection route has capacity for added residential units.",
    ],
    citations: [2, 3],
  },
];

export const MOCK_VERDICT: Verdict = {
  question: DEMO_QUESTION,
  forAgents: ["developer", "transportation", "economist"],
  againstAgents: [
    "environmentalist",
    "city-attorney",
    "resident-advocate",
  ],
  synthesis:
    "Conditional approval for a 3-story mixed-use project (retail/commercial ground floor, up to 24 residential units above) is recommended. Development should proceed only with: (1) stormwater detention meeting Zone AE requirements, (2) a voluntary 10% affordable unit set-aside or in-lieu contribution, and (3) design review for compatibility with the comp plan corridor designation. The trade-off is clear: economic and land-use potential exists, but flood risk and equity concerns require binding conditions—not optional incentives—to align with public interest.",
  tradeOffSeverity: "moderate",
  citations: MOCK_CITATIONS,
  transcript: [
    {
      agentId: "mayor",
      message:
        "Dispatching research mandates to all experts on parcel 1234 W 49th St. Focus: zoning envelope, flood constraints, fiscal impact, and equity.",
      timestamp: "0:02",
    },
    {
      agentId: "developer",
      message:
        "C-2 district supports mixed-use to 4 stories. Site meets lot coverage and setback minimums.",
      timestamp: "0:18",
    },
    {
      agentId: "environmentalist",
      message:
        "Zone AE is non-negotiable. Current stormwater CIP doesn't cover this basin—off-site mitigation or detention is mandatory.",
      timestamp: "0:24",
    },
    {
      agentId: "resident-advocate",
      message:
        "Without affordability requirements, this project accelerates gentrification pressure on adjacent renters.",
      timestamp: "0:31",
    },
    {
      agentId: "economist",
      message:
        "Fiscal math works at 3 stories. Going to 4 without mitigation costs erodes the tax increment.",
      timestamp: "0:38",
    },
    {
      agentId: "city-attorney",
      message:
        "Comp plan consistency is achievable with design review. Residential above 3 stories triggers additional hearings.",
      timestamp: "0:45",
    },
    {
      agentId: "mayor",
      message:
        "Synthesizing: conditional approval at 3 stories with stormwater and affordability binding conditions.",
      timestamp: "0:52",
    },
  ],
};

export const STATIC_RESOURCES: ResourceLink[] = [
  {
    id: "r1",
    title: "How to read Hialeah zoning districts",
    description: "Quick primer on C-1, C-2, and mixed-use designations.",
    type: "link",
    url: "#",
  },
  {
    id: "r2",
    title: "Understanding municipal budgets",
    description: "What millage rates, CIP, and general fund actually mean.",
    type: "link",
    url: "#",
  },
  {
    id: "r3",
    title: "GIS & parcel lookup glossary",
    description: "FEMA zones, lot coverage, setbacks, and FAR explained.",
    type: "link",
    url: "#",
  },
];

export const EMBEDDED_GUIDES: ResourceLink[] = [
  {
    id: "g1",
    title: "Land development checklist",
    description:
      "Step-by-step: zoning → environmental → utilities → public hearing. Know which expert to consult at each stage.",
    type: "guide",
  },
  {
    id: "g2",
    title: "Transportation impact basics",
    description:
      "Trip generation, level of service, and when a traffic study is required for your project.",
    type: "guide",
  },
];

export const CORPUS_SOURCES: ResourceLink[] = [
  {
    id: "c1",
    title: "Miami-Dade GIS Portal",
    description: "Parcel data, flood zones, and zoning layers for Hialeah.",
    type: "corpus",
    url: "https://www.miamidade.gov/global/gis/gis.page",
  },
  {
    id: "c2",
    title: "Hialeah Municipal Code (Zoning)",
    description: "Full zoning code indexed for retrieval.",
    type: "corpus",
    url: "https://library.municode.com/fl/hialeah",
  },
  {
    id: "c3",
    title: "FY2025 Audited Budget",
    description: "Most recent adopted budget with CIP line items.",
    type: "corpus",
    url: "https://www.hialeahfl.gov",
  },
  {
    id: "c4",
    title: "Census ACS — Hialeah",
    description: "Demographic and housing cost-burden data.",
    type: "corpus",
    url: "https://data.census.gov",
  },
];
