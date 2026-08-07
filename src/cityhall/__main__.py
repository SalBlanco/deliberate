"""CLI: put a question to city hall.

    python -m cityhall "Where are we most at risk for seasonal flooding?"
    python -m cityhall "What should we build here?" --location "500 E 4th Ave"
"""

from __future__ import annotations

import argparse
import logging
import sys
import time

from cityhall.graph import build_graph
from cityhall.schemas import ExpertBrief, Verdict


def _print_brief(b: ExpertBrief) -> None:
    print(f"\n  ══ {b.domain.value.upper()}  [{b.stance.value}]")
    print(f"     {b.headline}")
    if b.findings:
        print("     Findings:")
    for f in b.findings:
        print(f"       • ({f.confidence.value}) {f.claim}")
        for c in f.citations:
            print(f"         source: {c.url}")
    if b.risks:
        print("     Risks:")
        for r in b.risks:
            print(f"       ! {r}")
    if b.conditions:
        print("     Would support if:")
        for c in b.conditions:
            print(f"       + {c}")
    if b.unknowns:
        print("     Could not determine:")
        for u in b.unknowns:
            print(f"       ? {u}")


def _print_verdict(v: Verdict) -> None:
    print("\n" + "=" * 78)
    print("THE MAYOR'S VERDICT")
    print("=" * 78)
    print(f"\n{v.recommendation}\n")
    print(v.rationale)
    for label, items in (
        ("Trade-offs", v.key_tradeoffs),
        ("Conditions", v.conditions),
        ("Dissent", v.dissent),
        ("Next steps", v.next_steps),
        ("Open questions", v.open_questions),
    ):
        if items:
            print(f"\n{label}:")
            for i in items:
                print(f"  - {i}")
    print(f"\nConfidence: {v.confidence.value}")


def main() -> int:
    ap = argparse.ArgumentParser(prog="cityhall")
    ap.add_argument(
        "question", nargs="?", default=None, help="omit to be prompted for one"
    )
    ap.add_argument("--location", default=None)
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    if not args.question:
        print("\nPut a question to Hialeah city hall.")
        print('e.g. "Which intersections need their traffic lights retimed?"\n')
        try:
            args.question = input("Your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 1
        if not args.question:
            print("No question given.")
            return 1
        if args.location is None:
            loc = input("Location (optional, press enter to skip): ").strip()
            args.location = loc or None

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )

    from cityhall.config import get_settings
    from cityhall.models import describe

    s = get_settings()
    graph = build_graph()
    started = time.monotonic()

    print("\n" + "=" * 78)
    print(f"CITIZEN'S REQUEST: {args.question}")
    if args.location:
        print(f"Location: {args.location}")
    print(f"{s.jurisdiction} | {describe()}")
    print("=" * 78)
    print("\nThe Mayor is reading the request...\n")

    final = None
    # stream_mode="updates" gives one payload per node as it finishes, so the
    # committee visibly fills in rather than the terminal hanging for minutes.
    for chunk in graph.stream(
        {"question": args.question, "location": args.location},
        stream_mode="updates",
        config={"recursion_limit": 50},
    ):
        for node, update in chunk.items():
            if node == "dispatch" and update.get("dispatch"):
                d = update["dispatch"]
                print(f"Mayor reads this as: {d.interpretation}")
                print(f"Decision type: {d.decision_type}")
                print("Convened:")
                for t in d.tasks:
                    print(f"  - {t.domain.value}: {t.question}")
                print("\n--- RESEARCH (sources each member checks) ---\n")
            elif node == "expert" and update.get("briefs"):
                for b in update["briefs"]:
                    _print_brief(b)
            elif node == "debate" and update.get("debate"):
                for t in update["debate"]:
                    print(f"\n  ══ {t.domain.value.upper()} responds  (round {t.round_index})")
                    for o in t.objections:
                        print(f"     ✗ challenges {o.target_domain.value}: "
                              f"\"{o.target_claim}\"")
                        print(f"       {o.objection}")
                    for a in t.agreements:
                        print(f"     ✓ {a}")
                    for tr in t.tradeoffs:
                        print(f"     ⇄ {tr}")
                    if t.revised_stance:
                        print(f"     → revised stance: {t.revised_stance.value}")
                    if not (t.objections or t.agreements or t.tradeoffs):
                        print("     (no response — this seat did not engage)")
            elif node == "assemble":
                print("\n--- DELIBERATION ---")
            elif node == "tally_debate" and update.get("debate_round") is not None:
                done = update["debate_round"]
                total = s.debate_rounds
                if done < total:
                    print(f"\n--- DELIBERATION round {done + 1} ---")
            elif node == "verdict" and update.get("verdict"):
                final = update["verdict"]

    if final:
        _print_verdict(final)
    print(f"\n[{time.monotonic() - started:.0f}s]")
    return 0 if final else 1


if __name__ == "__main__":
    sys.exit(main())
