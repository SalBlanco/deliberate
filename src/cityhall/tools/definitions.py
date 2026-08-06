"""JSON-schema tool specs + their implementations."""

# TOOLS: dict[tool_name, (schema, ToolFn)]
#   schema = OpenAI function format {name, description, parameters}
#   ToolFn = async (args) -> str, wrapping a DataSource.query
#
# Roster (see each council/<domain>.py for who gets what):
#   query_parcels, query_zoning            -> arcgis
#   query_flood_zone, query_elevation      -> arcgis
#   query_utility_network                  -> arcgis
#   query_traffic_counts, query_crashes,
#     query_transit, query_signals         -> socrata / arcgis
#   query_311, query_work_orders,
#     query_permits, query_budget,
#     query_assessments                    -> socrata
#   query_census                           -> census
#   search_documents, search_statutes      -> documents
#   web_search, web_fetch                  -> web
#
# for_expert(spec) -> [schema], {name: fn}   (filtered by spec.tool_names)
#
# Writing these schemas for open models:
#   - few tools per expert. 4-6 is fine, 15 is not. small models pick badly from
#     long lists, and each expert only needs its own shelf anyway
#   - flat args, no nested objects. nested tool args are where open-model tool
#     calling breaks first
#   - enums over free strings wherever the value set is known — an enum is a
#     constraint the server can actually enforce during decoding
#   - the description is the prompt. say WHEN to call it, not just what it does,
#     and give an example argument value
#   - every tool returns TEXT, already summarized. returning raw JSON shifts the
#     summarization burden onto the model, which is the expensive place to do it
