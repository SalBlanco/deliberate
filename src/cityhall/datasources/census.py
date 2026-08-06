"""US Census / ACS — demographics, tenure, income, rent burden, commute."""

# Primary source for the Resident Advocate; supporting for the Economist.
#
# acs(variables[], geography, year=latest) -> rows
#   GET https://api.census.gov/data/{year}/acs/acs5?get=...&for=...&key=...
#   (key optional under 500 calls/day)
#
# geography helpers:
#   tract_for(point)     -> FIPS via the Census geocoder
#   tracts_within(point, radius) -> the affected area, not just one tract
#
# VARIABLES: friendly name -> ACS code, because raw codes are unreadable
#   median_household_income   B19013_001E
#   renter_occupied_units     B25003_003E
#   rent_burden_35pct_plus    B25070_...
#   pct_no_vehicle            B08201_...
#   race/ethnicity            B03002_...
#   ...keep this table curated; it doubles as the tool's arg enum
#
# Notes:
#   - ACS 5-year for tract level; 1-year is too noisy at that geography
#   - ALWAYS carry the margin of error. a tract-level estimate of 140 households
#     with an MOE of 90 is not a finding, and the model will report it as one
#     unless the summary makes the MOE impossible to miss
#   - report the tract/geography used in the citation locator
