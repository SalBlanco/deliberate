"""Local corpus — comprehensive plan, land development code, budget, CIP, studies."""

# The highest-value source in the system, and the one nobody has an API for.
# These are the PDFs that actually govern city decisions.
#
# Ingest (offline, scripts/ingest.py):
#   walk settings.corpus_dir -> extract text per page -> chunk (~800 tokens,
#   overlapping) -> embed -> persist to data/cache/index
#   keep doc title + page number on every chunk; page-level citation is the
#   whole point of using these
#
# search(query, doc_filter=None, k=6) -> [chunk + Citation(title, "p.NN")]
#   hybrid retrieval: BM25 + dense. BM25 alone carries a surprising amount here
#   because these documents are full of exact terms the query repeats verbatim
#   ("CG-2", "Policy 4.1.3", "millage")
#
# Embeddings: run a local open model (bge-small / e5-small / nomic-embed) via the
# same OpenAI-compatible /v1/embeddings endpoint. Do not add a second provider
# dependency just for this.
#
# CORPUS layout under data/reports/:
#   comprehensive_plan/  land_development_code/  budget/  cip/
#   studies/  resilience/  transportation/
# doc_filter maps a domain to its folders so each expert searches its own shelf
#
# Notes:
#   - the land development code is the single most cited document; make sure its
#     section numbering survives extraction
#   - scanned PDFs need OCR; flag them at ingest rather than indexing empty pages
