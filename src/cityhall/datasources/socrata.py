"""Socrata open-data portals — permits, 311, budget, crashes, code enforcement."""

# Most US city open-data portals run Socrata (data.<city>.gov). SoQL over HTTP.
#
# query(dataset_id, select=None, where=None, order=None, limit=100)
#   GET https://{domain}/resource/{dataset_id}.json?$where=...&$limit=...
#   header X-App-Token if configured (much higher rate limit, still free)
#
# discover(keyword) -> [dataset_id, name, description]
#   the catalog API. useful because dataset ids are opaque and change; let the
#   expert search rather than hardcoding ids per city
#
# DATASETS: dict[jurisdiction][logical_name] -> dataset_id
#   e.g. "building_permits", "traffic_counts", "311_requests", "evictions",
#        "budget_actuals", "crashes", "code_cases"
#   one config block per city
#
# Notes:
#   - SoQL supports aggregation ($select=count(*), avg(x) with $group). USE IT.
#     aggregate server-side; never pull 10k rows to count them
#   - date filters are string comparisons on floating timestamps — get the format
#     right or you silently get everything
#   - some portals are ArcGIS or CKAN instead; those need sibling connectors
