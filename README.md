# Deliberate — an AI City Hall

A citizen asks a question about their city. A simulated city government answers it —
with an orchestrator ("the Mayor"), eight domain experts who pull from their own
official sources, a structured debate between them, and a synthesized final
recommendation that names the trade-offs explicitly.

Runs on **Ollama** (local) or **Google's hosted Gemma** via the Gemini API.
Switch with `LLM_PROVIDER`; the graph code never changes.

```
Citizen's Request
      │
      ▼
Mayor's Dispatch ─────────────► analyzes the question, decomposes it into
      │                          domain-scoped tasks for the committee
      ▼
Expert Research  (parallel)  ── each expert searches its allowlisted official
      │                          sources, then files a cited brief
      ▼
Council Deliberation (rounds) ─ experts read each other's briefs, object,
      │                          concede, and surface trade-offs
      ▼
Final Verdict ────────────────► Mayor synthesizes a balanced recommendation
```

## The committee

| Domain             | Mandate                                                      |
| ------------------ | ------------------------------------------------------------ |
| Developer          | zoning, land use, parcels, construction feasibility          |
| Transportation     | traffic, transit, parking, road capacity                     |
| Environmentalist   | flood zones, elevation, drainage, heat, green space          |
| Economist          | budget, revenue, millage, jobs, fiscal impact                |
| City Attorney      | code compliance, comprehensive plan, statutory limits        |
| Resident Advocate  | displacement, affordability, access, equity                  |
| Public Works       | water, sewer, stormwater, solid waste capacity               |
| Energy             | grid capacity, utility load, renewables, resilience          |

Every finding must cite a URL the expert actually retrieved. Citations whose hosts
are outside that seat's allowlist (or were never returned by search/fetch) are
stripped before the brief reaches the Mayor.

## Layout

```
src/cityhall/
  config.py          settings (provider, models, jurisdiction, debate shape)
  schemas.py         objects that cross a phase boundary
  models.py          mayor_llm() / expert_llm() for ollama | google
  council/
    roster.py        the eight seats: mandate, lens, guidance
  research/
    sources.py       per-seat allowlists + host matching
    tools.py         search_sources / fetch_page (allowlist-enforced)
  graph/
    state.py         CouncilState + Send payloads
    nodes.py         dispatch, expert, debate, verdict
    build.py         LangGraph wiring (parallel fan-out via Send)
  __main__.py        CLI
  api/               FastAPI scaffold (not wired yet)
  datasources/       planned ArcGIS / Socrata / Census connectors (stubs)
  prompts/           earlier prompt drafts; live prompts live in graph/nodes.py
  store/             session persistence scaffold (not wired yet)
```

## Running it

```bash
# Avoid Anaconda's channel ToS gate (conda-forge only):
conda create -n deliberate -y --override-channels -c conda-forge \
    python=3.12 "httpx>=0.27" "pydantic>=2.9" "lxml>=5.0"
conda activate deliberate
pip install -e ".[dev]"

cp .env.example .env

ollama pull llama3.1:8b          # or whatever MAYOR_MODEL / EXPERT_MODEL you set

PYTHONPATH=src python -m cityhall "Where in Hialeah are we most at risk for seasonal flooding?"
PYTHONPATH=src python -m cityhall "What should we build on this empty downtown parcel?" \
    --location "Palm Ave & E 4th St" -v
```

Override models per run without editing config:

```bash
MAYOR_MODEL=llama3.1:8b EXPERT_MODEL=llama3.1:8b DEBATE_ROUNDS=0 \
  PYTHONPATH=src python -m cityhall "..."
```

Hosted Gemma instead of Ollama:

```bash
# .env: LLM_PROVIDER=google, GOOGLE_API_KEY=...
PYTHONPATH=src python scripts/check_provider.py
PYTHONPATH=src python -m cityhall "..."
```

Ollama serializes requests by default, which silently defeats the 8-way fan-out.
Set these on the server before a real run:

```bash
OLLAMA_NUM_PARALLEL=8
OLLAMA_MAX_LOADED_MODELS=2
OLLAMA_KEEP_ALIVE=-1
```

## Status

Runnable LangGraph MVP: dispatch → parallel research → N debate rounds → verdict,
with allowlisted web search against Hialeah / Miami-Dade / federal publishers of
record. Pre-indexed GIS / zoning / budget / Census connectors under `datasources/`
and the FastAPI SSE surface under `api/` are still stubs.
