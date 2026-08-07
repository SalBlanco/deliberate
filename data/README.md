# Data

## `reports/` — the local corpus

The PDFs that actually govern city decisions. Indexed by
`datasources/documents.py`; page-level citations come from here.

```
reports/
  comprehensive_plan/       the future land use map and its policies
  land_development_code/    zoning districts, dimensional standards, procedures
  budget/                   adopted budget, CAFR
  cip/                      capital improvement program
  studies/                  corridor studies, traffic impact analyses
  resilience/               climate/resilience plans, watershed studies
  transportation/           MPO long range plan, transit development plan
```

Drop PDFs in, run `scripts/ingest.py`, and every expert can cite them.

Nothing here is committed — sizes are large and most of it is
jurisdiction-specific. Start with the comprehensive plan and the land development
code; those two carry most questions.

## `map/` — demo geospatial corpus

Curated Hialeah GeoJSON for the interactive site-context map:

- `sites.json` — sample sites matching the UI question chips
- `hialeah_demo.geojson` — domain layers (zoning, flood, traffic, census, utilities, …)

Served by `/api/map/context` and `/api/map/geojson`. Not live GIS.

## `cache/` — gitignored

Cached source pulls (ArcGIS, Socrata, web fetches) and the document index. Safe
to delete; it rebuilds.

## `sessions/` — gitignored

Saved `CouncilSession` JSON. A saved run replays into the UI without spending
GPU minutes, which is worth having before a demo.
