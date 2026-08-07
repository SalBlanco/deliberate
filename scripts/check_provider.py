"""Preflight for the Google provider.

Confirms three things before you burn a run on them:
  1. the key authenticates
  2. the Gemma model IDs in .env actually exist for your account
  3. tool calling works — the expert nodes are useless without it

    PYTHONPATH=src python scripts/check_provider.py
"""

from __future__ import annotations

import sys

from cityhall.config import get_settings


def main() -> int:
    s = get_settings()
    print(f"provider: {s.llm_provider}")

    if s.llm_provider != "google":
        print("Set LLM_PROVIDER=google in .env to check the hosted provider.")
        return 1
    if not s.google_api_key:
        print("GOOGLE_API_KEY is empty. Paste your key into .env.")
        print("Get one at https://aistudio.google.com/apikey")
        return 1

    # 1. what Gemma models does this key actually see?
    print("\n-- Gemma models available to your key --")
    available: set[str] = set()
    try:
        from google import genai

        client = genai.Client(api_key=s.google_api_key)
        for m in client.models.list():
            name = m.name.removeprefix("models/")
            available.add(name)
            if "gemma" in name.lower():
                print(f"  {name}")
    except Exception as exc:
        print(f"  could not list models: {type(exc).__name__}: {exc}")

    for label, want in (
        ("mayor", s.google_mayor_model),
        ("expert", s.google_expert_model),
    ):
        if not available:
            print(f"\n?  {label}: {want} (could not verify — listing failed)")
        elif want in available:
            print(f"\nOK {label}: {want}")
        else:
            print(f"\nX  {label}: {want} NOT available to this key")
            close = sorted(n for n in available if "gemma" in n.lower())
            if close:
                print(f"   try one of: {', '.join(close)}")

    # 2. a real call, with a tool bound
    print("\n-- live call + tool calling --")
    try:
        from langchain_core.tools import StructuredTool

        from cityhall.models import expert_llm

        def _ping(query: str) -> str:
            """Look up a fact."""
            return "ok"

        tool = StructuredTool.from_function(
            func=_ping, name="search_sources", description="Search official sources."
        )
        resp = expert_llm().bind_tools([tool]).invoke(
            "Use search_sources to look up the flood zone for Hialeah, FL."
        )
        calls = getattr(resp, "tool_calls", None)
        if calls:
            print(f"OK tool calling works: {calls[0]['name']}({calls[0]['args']})")
        else:
            print("X  model replied but requested no tool call.")
            print("   Expert research needs this. Text preview:")
            print(f"   {str(resp.content)[:200]}")
            return 1
    except Exception as exc:
        print(f"X  live call failed: {type(exc).__name__}: {exc}")
        return 1

    print("\nReady. Run: PYTHONPATH=src python -m cityhall \"<question>\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
