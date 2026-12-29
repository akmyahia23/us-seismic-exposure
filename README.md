# us-seismic-exposure

Counts magnitude 5 and larger earthquakes by U.S. state from the U.S. Geological Survey earthquake catalog.

Part of a research programme on qualifying recycled-aggregate concrete for structural use in U.S. seismic regions. Related repositories: `rac-test-database`, `rac-strength-reliability`, `cyclic-hysteresis-metrics`, `seismic-demand-lookup`, `us-seismic-exposure`.

## Why

It gives a reproducible answer, from primary data, to how widely damaging-size earthquakes occur across the United
States, and so how widely earthquake-resistant construction matters.

## Method

Events are requested from the USGS catalog inside three latitude-longitude boxes: the conterminous United States,
Alaska east of the 180th meridian, and Hawaii. A box also covers parts of Canada, Mexico and the ocean, so each event is
assigned to a state from the catalog's own place description (for example "12 km SW of Ferndale, CA" or "Central
Alaska"). Events whose description names no U.S. state are listed separately and counted for no state.

## Run

```
pip install -r requirements.txt
python -m exposure fetch --start 1975-01-01 --end 2025-12-31 --minmag 5 --out data
python -m exposure report data/usgs_events_m5.0_1975-01-01_2025-12-31.csv --out results
python -m pytest
```

## Result from the live catalog

Magnitude ≥ 5.0, 1 January 1975 to 31 December 2025, downloaded 28 December 2026: 2,887 events in the three boxes,
of which 2,572 were assigned to a state and 315 were not.

| State | Events | Largest magnitude |
|---|---|---|
| Alaska | 2,187 | 8.2 |
| California | 217 | 7.3 |
| Hawaii | 47 | 7.7 |
| Nevada | 29 | 6.1 |
| Washington | 23 | 6.8 |
| Idaho | 11 | 6.9 |
| Wyoming | 9 | 5.9 |
| Texas | 8 | 5.7 |
| Utah | 6 | 6.1 |
| Montana | 6 | 5.8 |
| Oklahoma | 5 | 5.8 |
| Arizona | 4 | 5.3 |
| Oregon | 4 | 6.0 |
| Maine, Colorado, Illinois, New York, New Mexico | 2 each | 5.2–5.7 |
| Kentucky, Louisiana, Ohio, North Carolina, Pennsylvania, Virginia | 1 each | 5.0–5.8 |

**24 states** recorded at least one magnitude 5+ earthquake in the period. Outside California, Alaska and Hawaii there
were 121 such events in 21 states.

## Limits

- A count of earthquakes is not a measure of hazard or risk. The authoritative hazard assessment is the USGS National
  Seismic Hazard Model; design values come from `seismic-demand-lookup`.
- Assignment follows the catalog's place text, which names the nearest populated place. Offshore events are therefore
  counted for the nearest state; this is most significant for Alaska.
- The 315 unassigned events are mostly in Mexico, Canada and open ocean, plus a few with non-standard descriptions
  (for example two labelled "Ridgecrest Earthquake Sequence"). They are listed in `results/unassigned_events.csv`.
- The Aleutian Islands west of the 180th meridian are outside the Alaska box.
- Catalog completeness and magnitude types vary over the period.

## Data

U.S. Geological Survey, Advanced National Seismic System Comprehensive Earthquake Catalog (ComCat), via the FDSN event
web service, <https://earthquake.usgs.gov/fdsnws/event/1/>. USGS-authored data are in the U.S. public domain. The
downloaded extract is stored unmodified in `data/`.

## Scope and limits

This is research software. It is not a design tool, and nothing it reports is a substitute for the judgment of the licensed engineer responsible for a structure.

