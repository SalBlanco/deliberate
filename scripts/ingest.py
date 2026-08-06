"""Build the document index from data/reports/.

Walk corpus_dir -> extract per-page text -> chunk ~800 tokens with overlap ->
embed via the OpenAI-compatible /v1/embeddings endpoint -> persist to
data/cache/index. Keep doc title + page number on every chunk.

Flag scanned PDFs that extract to empty text rather than indexing blank pages.

Run: python scripts/ingest.py [--rebuild]
"""
