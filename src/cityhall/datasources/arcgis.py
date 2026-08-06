"""Esri FeatureServer / MapServer — parcels, zoning, flood, elevation, utilities."""

# The workhorse. Almost every US city publishes its GIS as ArcGIS REST, and
# almost all of it is open without a key.
#
# query_layer(layer_url, where=None, geometry=None, out_fields="*", limit=50)
#   GET {layer}/query?f=json&where=...&outFields=...&returnGeometry=false
#   spatial filter: geometry + geometryType + spatialRel=esriSpatialRelIntersects
#
# Named helpers (layer URLs come from settings.arcgis_base_url + config map):
#   parcels_at(address_or_point)   -> parcel id, owner, lot size, land use
#   zoning_at(point)               -> district code, overlays
#   flood_zone_at(point)           -> FEMA zone, base flood elevation
#   elevation_at(point)            -> ground elevation
#   intersects(layer, point)       -> generic "is it in this polygon"
#
# geocode(address) -> point
#   Census geocoder (free, no key) or the city's own locator service
#
# Practical notes:
#   - layer schemas differ per city. keep the field-name mapping in config, not
#     in code, so a new jurisdiction is a config change
#   - returnGeometry=false unless you need it — geometry is 90% of the payload
#     and none of it is readable by the model
#   - respect maxRecordCount (often 1000/2000); paginate with resultOffset
#   - summarize to counts + the few relevant attributes before returning
