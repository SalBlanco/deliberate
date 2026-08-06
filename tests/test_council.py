"""Committee wiring and expert behavior."""

# registry:
#   - all 8 domains present, one spec each
#   - every spec's tool_names exist in tools.definitions
#   - every spec's source_ids exist in datasources.registry
#   (these three catch the typo that silently gives an expert no tools)
#
# expert.research:
#   - uncited finding gets demoted or moved to unknowns
#   - tool failure surfaces in unknowns, does not raise
#   - hit_iteration_cap -> brief notes incomplete research
#
# protocol (text tool mode):
#   - parses the canonical THOUGHT/TOOL/ARGS shape
#   - tolerates markdown bolding, missing colon, fenced ARGS
#   - unparseable twice -> falls back to treating text as final answer
#
# debate:
#   - a round with zero objections is flagged (sycophancy check)
#   - unresolved[] captures objections nobody conceded
