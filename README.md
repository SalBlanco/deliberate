# Deliberate — an AI City Hall

A citizen asks a question about their city. A simulated city government answers it —
with an orchestrator ("the Mayor"), eight domain experts who pull from their own data
sources, a structured debate between them, and a synthesized final recommendation.

Runs entirely on **open-source models**. Every call goes through an OpenAI-compatible
endpoint, so vLLM, Ollama, llama.cpp, TGI, Together, Groq, Fireworks, and OpenRouter
are all drop-in — you change `LLM_BASE_URL` and `LLM_MODEL`, not agent code.

```
Citizen's Request
      │
      ▼
Mayor's Dispatch ─────────────► analyzes the question, decomposes it into
      │                          domain-scoped tasks for the committee
      ▼
Expert Research  (parallel)  ── each expert queries its own databases,
      │                          reports, and websites, then files a brief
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

## Designing for open models

Three assumptions shaped the layout, all of them about capability spread across
open-weight models rather than about any one model:

1. **Structured output is negotiated, not assumed.** `llm/structured.py` implements
   three strategies — server-side guided decoding (`json_schema`), plain JSON mode,
   and a prompt-and-repair fallback that works on anything. Set `LLM_STRUCTURED_MODE`
   to match your server; the agent code above it never changes.
2. **Tool calling has a fallback.** Native OpenAI-style `tools` works on Qwen,
   Mistral, Llama 3.x and friends, but quality varies. Set
   `LLM_NATIVE_TOOL_CALLING=false` to switch every expert to the ReAct-style text
   protocol in `council/protocol.py` instead.
3. **Roles are separately sized.** The Mayor does the hard reasoning (decomposition,
   synthesis) and wants your biggest model. The eight experts run in parallel and are
   the main cost/latency lever, so `LLM_EXPERT_MODEL` can be much smaller.

Reasonable starting points: `Qwen/Qwen3-32B` or `Llama-3.3-70B-Instruct` for the Mayor,
`Qwen/Qwen3-8B` or `Mistral-Small-24B` for experts.

## Layout

```
src/cityhall/
  config.py          settings, per-role model selection, jurisdiction defaults
  schemas.py         every object that crosses a phase boundary
  llm/
    client.py        OpenAI-compatible async client: retries, concurrency, streaming
    structured.py    schema enforcement across three server capability levels
    tools.py         native tool-call loop + text-protocol fallback
  pipeline.py        drives Dispatch → Research → Deliberation → Verdict
  mayor/
    dispatch.py      question → committee task list
    verdict.py       briefs + debate → final recommendation
  council/
    base.py          Expert: research() and respond() against one domain
    registry.py      name → ExpertSpec lookup
    protocol.py      text-based tool protocol for models without native calling
    <domain>.py      one spec per committee member (mandate, sources, tools)
  deliberation/
    debate.py        multi-round cross-examination between experts
  datasources/
    base.py          DataSource protocol every connector implements
    registry.py      which sources each domain is allowed to touch
    arcgis.py        parcels, zoning, flood, elevation (Esri FeatureServer)
    socrata.py       municipal open-data portals
    census.py        ACS demographics and housing
    documents.py     local corpus: comp plan, budget, CIP, annual reports
    web.py           search + fetch, domain-scoped allowlists
  tools/
    definitions.py   JSON-schema tool specs exposed to each expert
  prompts/           shared prompt templates (per-expert briefs live in council/)
  api/               FastAPI app, routes, SSE transcript stream
  store/             session transcript persistence
```

## Running it

Serve a model (vLLM shown; Ollama and the hosted providers work the same way):

```bash
vllm serve Qwen/Qwen3-32B --port 8000 --enable-auto-tool-choice --tool-call-parser hermes
```

Then:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env      # point LLM_BASE_URL at your server
uvicorn cityhall.api.app:app --reload --port 8080
```

```bash
curl -N localhost:8080/api/deliberate \
  -H 'content-type: application/json' \
  -d '{"question": "What should we build on this empty downtown parcel?"}'
```

## Status

Scaffold. Every module has its contract defined; bodies marked `TODO` are unimplemented.
Start with `pipeline.py` — it names every seam in the system.
