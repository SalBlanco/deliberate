"""Vercel entrypoint.

Vercel resolves a Python entrypoint by looking for a top-level `app` in one of
app.py / index.py / server.py / main.py / wsgi.py / asgi.py, at the repo root or
under src/, app/, api/. The real application lives in src/cityhall/api/app.py,
which is a src-layout package path Vercel does not resolve on its own, so this
module puts src/ on sys.path and re-exports the ASGI app.

Local use is unchanged: `uvicorn app:app --reload` works from the repo root.
"""

from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cityhall.api.app import app  # noqa: E402

__all__ = ["app"]
