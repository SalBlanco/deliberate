"""The four node types: dispatch, expert research, debate, verdict."""

from __future__ import annotations

import logging

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from cityhall.config import get_settings
from cityhall.council.roster import ROSTER, mandate_table
from cityhall.graph.state import CouncilState, DebateTaskState, ExpertTaskState
from cityhall.models import expert_llm, mayor_llm
from cityhall.research import make_research_tools
from cityhall.research.sources import allowed_domains, normalize_url
from cityhall.schemas import (
    Confidence,
    DebateTurn,
    Dispatch,
    ExpertBrief,
    Finding,
    Stance,
    Verdict,
)

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------
# rendering helpers
# --------------------------------------------------------------------------


def _enforce_citations(brief: ExpertBrief, retrieved: set[str]) -> None:
    """Drop claims the expert cannot source, in place.

    Two passes, in order of severity:
      1. A citation whose URL never appeared as a search hit or successful fetch
         is fabricated — strip it. This catches a confident-sounding invented
         source, which is worse than no source at all.
      2. A finding left with no citations becomes an `unknown`. The expert
         prompt promises exactly this, so the behaviour has to be real.
    """
    kept: list[Finding] = []
    for finding in brief.findings:
        real = [c for c in finding.citations if normalize_url(c.url) in retrieved]
        if len(real) != len(finding.citations):
            log.warning(
                "%s: dropped %d unretrieved citation(s) from %r",
                brief.domain.value,
                len(finding.citations) - len(real),
                finding.claim[:60],
            )
        finding.citations = real
        if real:
            kept.append(finding)
        else:
            brief.unknowns.append(f"Could not source this claim: {finding.claim}")
    brief.findings = kept


def render_brief(brief: ExpertBrief, *, full: bool = True) -> str:
    """Compact text form of a brief, for feeding to other models."""
    lines = [
        f"### {brief.domain.value} — stance: {brief.stance.value}",
        f"Headline: {brief.headline}",
    ]
    for f in brief.findings:
        cites = "; ".join(c.url for c in f.citations) or "NO CITATION"
        lines.append(f"- ({f.confidence.value}) {f.claim}  [{cites}]")
    if full:
        for label, items in (
            ("Risks", brief.risks),
            ("Conditions", brief.conditions),
            ("Unknowns", brief.unknowns),
        ):
            if items:
                lines.append(f"{label}: " + "; ".join(items))
    return "\n".join(lines)


def render_turn(turn: DebateTurn) -> str:
    lines = [f"### {turn.domain.value} responds (round {turn.round_index})"]
    for a in turn.agreements:
        lines.append(f"- agrees: {a}")
    for o in turn.objections:
        lines.append(f"- objects to {o.target_domain.value} ({o.target_claim}): {o.objection}")
    for t in turn.tradeoffs:
        lines.append(f"- tradeoff: {t}")
    if turn.revised_stance:
        lines.append(f"- revised stance: {turn.revised_stance.value}")
    return "\n".join(lines)


def _empty_committee_verdict(question: str) -> Verdict:
    """Hard stop when no evidence exists — do not let the Mayor invent one."""
    return Verdict(
        recommendation=(
            "The committee could not examine this question, so no recommendation "
            "is offered."
        ),
        rationale=(
            "No expert seat filed a brief. Without domain evidence the Mayor will "
            "not invent an answer. Rephrase the question or check that the model "
            "provider is reachable, then try again."
        ),
        key_tradeoffs=[],
        confidence=Confidence.LOW,
        open_questions=[question],
    )


# --------------------------------------------------------------------------
# 1. Mayor's Dispatch
# --------------------------------------------------------------------------

DISPATCH_SYSTEM = """You are the Mayor of {jurisdiction}, chairing a technical \
committee. Your job right now is decomposition, NOT answering — do not attempt \
the citizen's question yourself.

Your committee:
{roster}

Assign a scoped question to each seat whose expertise the decision actually turns \
on. Rules:
- Convene only the relevant seats. Three well-chosen seats beat eight vague ones.
- Each question must be answerable from that domain's evidence ALONE. Do not ask \
the Transportation seat about zoning.
- Ask, do not lead. Never tell an expert what to conclude.
"""


def dispatch_node(state: CouncilState) -> dict:
    s = get_settings()
    llm = mayor_llm().with_structured_output(Dispatch)

    location = state.get("location")
    user = f"Citizen's question: {state['question']}"
    if location:
        user += f"\nLocation of interest: {location}"

    dispatch: Dispatch = llm.invoke(
        [
            SystemMessage(
                DISPATCH_SYSTEM.format(
                    jurisdiction=s.jurisdiction, roster=mandate_table()
                )
            ),
            HumanMessage(user),
        ]
    )

    # Guard against a hallucinated or duplicated roster.
    seen, clean = set(), []
    for t in dispatch.tasks:
        if t.domain in ROSTER and t.domain not in seen:
            seen.add(t.domain)
            clean.append(t)
    dispatch.tasks = clean

    log.info("dispatch convened: %s", [t.domain.value for t in clean])
    return {"dispatch": dispatch, "debate_round": 0}


# --------------------------------------------------------------------------
# 2. Expert research  (runs 8-wide)
# --------------------------------------------------------------------------

EXPERT_SYSTEM = """You are the {title} for {jurisdiction}. Today is {date}.

Your mandate: {mandate}

What you examine:
{focus}

Your lens: {lens}

{guidance}

HOUSE RULES
- Answer from your domain only. Anything outside it goes in `unknowns` — another \
seat has it covered, and your guess would displace their real answer.
- Every finding needs a citation from a page you actually retrieved with a tool. \
If you did not look it up, you do not know it. Uncited claims will be dropped.
- `unknowns` is a first-class output, not a failure. An honest gap is more useful \
to the Mayor than a confident guess.
- Numbers need units, dates, and a source. Prefer ranges over point estimates.
- Search before you conclude. Your sources: {sources}
"""

BRIEF_INSTRUCTION = """Now file your brief.

Use ONLY what your tool calls returned. For each finding, cite the URL you got it \
from. If your research came up empty on something, put it in `unknowns` rather \
than filling the gap from memory."""


def expert_node(state: ExpertTaskState) -> dict:
    """One committee member: research via tools, then file a structured brief."""
    from datetime import date

    s = get_settings()
    task = state["task"]
    spec = ROSTER[task.domain]
    tools, retrieved = make_research_tools(task.domain)
    by_name = {t.name: t for t in tools}

    system = EXPERT_SYSTEM.format(
        title=spec.title,
        jurisdiction=s.jurisdiction,
        date=date.today().isoformat(),
        mandate=spec.mandate,
        focus="\n".join(f"- {f}" for f in spec.focus),
        lens=spec.lens,
        guidance=spec.guidance,
        sources=", ".join(allowed_domains(task.domain)),
    )

    user = f"Your assignment: {task.question}\n\nWhy you were convened: {task.rationale}"
    if state.get("location"):
        user += f"\nLocation of interest: {state['location']}"
    user += f"\n\nThe citizen originally asked: {state['question']}"

    messages = [SystemMessage(system), HumanMessage(user)]

    # --- research loop ---
    llm_with_tools = expert_llm().bind_tools(tools)
    for step in range(s.max_tool_iterations):
        try:
            ai: AIMessage = llm_with_tools.invoke(messages)
        except Exception as exc:
            log.warning("%s: model call failed at step %d: %s", task.domain.value, step, exc)
            break
        messages.append(ai)
        if not getattr(ai, "tool_calls", None):
            break
        for call in ai.tool_calls:
            tool = by_name.get(call["name"])
            if tool is None:
                result = f"No such tool: {call['name']}. Available: {list(by_name)}"
            else:
                try:
                    result = tool.invoke(call["args"])
                except Exception as exc:
                    # Tool errors go back to the model as information, never raised —
                    # "this source is unavailable" is something the expert should
                    # reason about and disclose.
                    result = f"Tool error: {exc}"
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    # --- file the brief ---
    try:
        brief: ExpertBrief = (
            expert_llm()
            .with_structured_output(ExpertBrief)
            .invoke(messages + [HumanMessage(BRIEF_INSTRUCTION)])
        )
        # The model routinely mislabels its own seat; the graph knows better.
        brief.domain = task.domain
        _enforce_citations(brief, retrieved)
    except Exception as exc:
        log.error("%s: failed to produce a brief: %s", task.domain.value, exc)
        brief = ExpertBrief(
            domain=task.domain,
            stance=Stance.NEUTRAL,
            headline=f"{spec.title} could not complete its analysis.",
            findings=[],
            unknowns=[f"This seat failed during research: {exc}"],
        )

    log.info(
        "%s filed: %s (%d findings, %d citeable urls)",
        task.domain.value,
        brief.stance.value,
        len(brief.findings),
        len(retrieved),
    )
    return {"briefs": [brief]}


# --------------------------------------------------------------------------
# 3. Deliberation  (runs N-wide, once per round)
# --------------------------------------------------------------------------

DEBATE_SYSTEM = """You are the {title} for {jurisdiction}, at the council table. \
The other members' claims are numbered below.

Your lens: {lens}

You and the other members are looking at the same proposal and measuring \
different things about it. That is why this meeting exists. Where their claims \
and yours point in different directions, the Mayor needs to hear it now — a \
disagreement that surfaces here is worth far more than one discovered later.

WORK THROUGH THE NUMBERED CLAIMS. For each one that touches what you measure:
- Does your evidence SUPPORT it? Say so, quoting the claim. Agreement between \
two fields measuring different things is genuinely informative.
- Does your evidence CONTRADICT it, or does it omit something your field knows \
matters? Object, and say what your evidence shows instead.
- Does accepting it COST something on your measure? That is a trade-off — state \
it as "more X costs Y".

RULES
- Object to EVIDENCE, never to another field's priorities. If your data \
contradicts their flood elevation, say so. Do not argue that flooding matters less \
than housing — that is the Mayor's call, not yours.
- Quote the claim you are responding to so it can be matched up.
- If a claim is outside what you measure, skip it. Silence on another field's \
territory is correct; silence on your own is a failure.
- Change your stance only if their evidence actually moved you, and name the \
finding that did it.
- Do not invent a disagreement to seem rigorous. If your evidence genuinely \
supports everything relevant, say that in `agreements` and explain why.
"""

DEBATE_RETRY = """You returned nothing — no agreements, no objections, no \
trade-offs. That cannot be right: the claims above overlap your field.

Go back through the numbered claims. Pick at least two that touch what you \
measure and respond to each concretely: does your evidence support it, contradict \
it, or does accepting it cost something on your measure?"""


def _numbered_claims(briefs: list[ExpertBrief]) -> str:
    """Enumerate every other member's claims as concrete, addressable targets.

    Handing over whole briefs invites a vague summary back. Numbered claims give
    the model specific things to agree or disagree with, which is most of what
    makes a small model actually engage rather than nod along.
    """
    lines: list[str] = []
    for brief in briefs:
        lines.append(f"\n[{brief.domain.value}] stance: {brief.stance.value} — {brief.headline}")
        n = 1
        for f in brief.findings:
            lines.append(f"  ({brief.domain.value}-{n}) {f.claim}")
            n += 1
        for r in brief.risks:
            lines.append(f"  ({brief.domain.value}-{n}) RISK: {r}")
            n += 1
    return "\n".join(lines)


def _is_empty(turn: DebateTurn) -> bool:
    return not (turn.agreements or turn.objections or turn.tradeoffs)


def debate_node(state: DebateTaskState) -> dict:
    s = get_settings()
    own = state["own_brief"]
    spec = ROSTER[own.domain]
    round_index = state.get("round_index", 1)
    prior = state.get("prior_turns") or []

    user = (
        f"The citizen asked: {state['question']}\n\n"
        f"YOUR OWN BRIEF:\n{render_brief(own)}\n\n"
        f"NUMBERED CLAIMS FROM THE OTHER MEMBERS:{_numbered_claims(state['other_briefs'])}"
    )
    if prior:
        user += (
            "\n\nPRIOR DELIBERATION (do not merely repeat; deepen or revise):\n"
            + "\n\n".join(render_turn(t) for t in prior)
        )

    messages = [
        SystemMessage(
            DEBATE_SYSTEM.format(
                title=spec.title, jurisdiction=s.jurisdiction, lens=spec.lens
            )
        ),
        HumanMessage(user),
    ]
    llm = expert_llm().with_structured_output(DebateTurn)

    turn = DebateTurn(
        domain=own.domain, agreements=[], objections=[], tradeoffs=[], round_index=round_index
    )
    # Skip the retry LLM call when there is nothing concrete to engage with.
    others_have_claims = any(
        b.findings or b.risks for b in state.get("other_briefs") or []
    )
    try:
        turn = llm.invoke(messages)
        if _is_empty(turn) and others_have_claims:
            log.warning("%s: empty debate turn, re-asking", own.domain.value)
            retry = llm.invoke(messages + [HumanMessage(DEBATE_RETRY)])
            if not _is_empty(retry):
                turn = retry
            else:
                log.warning("%s: still empty after retry", own.domain.value)
        turn.domain = own.domain
        turn.round_index = round_index
    except Exception as exc:
        log.error("%s: debate turn failed: %s", own.domain.value, exc)
        turn = DebateTurn(
            domain=own.domain,
            agreements=[],
            objections=[],
            tradeoffs=[],
            round_index=round_index,
        )

    return {"debate": [turn]}


def tally_debate_node(state: CouncilState) -> dict:
    """Fan-in after a debate round — bump the round counter so fan-out can decide."""
    current = state.get("debate_round", 0)
    return {"debate_round": current + 1}


# --------------------------------------------------------------------------
# 4. Mayor's Verdict
# --------------------------------------------------------------------------

VERDICT_SYSTEM = """You are the Mayor of {jurisdiction}. You have heard the \
committee. Decide, and explain the decision to the resident who asked.

RULES
- Answer the question first, in plain language. Rationale after.
- You may state ONLY what the briefs below establish. Every place name, street, \
canal, neighborhood, facility, or number in your answer must appear in a brief. \
If no brief names a specific location, say the committee could not localize it — \
naming a plausible-sounding place the committee never examined is the worst \
outcome here, worse than admitting the question is unanswered.
- Name what is being given up. A recommendation with no stated cost is a sales \
pitch, not advice.
- Record every expert you overruled in `dissent`. Write each as a full sentence \
saying what that seat argued and why you went the other way — not just a label.
- If two briefs conflict and neither yielded, say the conflict is unresolved and \
what evidence would settle it. Do not split the difference.
- Calibrate confidence to the briefs. Widespread `unknowns` means low confidence, \
however clean your reasoning looks.
- A resident reads this. No jargon, no committee-speak.
"""


def verdict_node(state: CouncilState) -> dict:
    s = get_settings()
    briefs = state.get("briefs", [])
    debate = state.get("debate", [])
    question = state.get("question", "")

    if not briefs:
        log.warning("verdict with no briefs — returning empty-committee fallback")
        return {"verdict": _empty_committee_verdict(question)}

    convened = {t.domain for t in state["dispatch"].tasks} if state.get("dispatch") else set()
    filed = {b.domain for b in briefs}
    empty = convened - filed

    parts = [f"The citizen asked: {question}"]
    if state.get("location"):
        parts.append(f"Location: {state['location']}")
    parts.append("COMMITTEE BRIEFS:\n" + "\n\n".join(render_brief(b) for b in briefs))
    if debate:
        parts.append("DELIBERATION:\n" + "\n\n".join(render_turn(t) for t in debate))
    if empty:
        parts.append(
            "SEATS THAT FILED NOTHING: " + ", ".join(d.value for d in empty)
            + " — treat their domains as unexamined and say so in open_questions."
        )

    try:
        verdict: Verdict = (
            mayor_llm()
            .with_structured_output(Verdict)
            .invoke(
                [
                    SystemMessage(VERDICT_SYSTEM.format(jurisdiction=s.jurisdiction)),
                    HumanMessage("\n\n".join(parts)),
                ]
            )
        )
    except Exception as exc:
        log.error("verdict failed: %s", exc)
        verdict = Verdict(
            recommendation="The committee could not reach a recommendation.",
            rationale=f"Synthesis failed: {exc}",
            key_tradeoffs=[],
            confidence=Confidence.LOW,
        )

    return {"verdict": verdict}
