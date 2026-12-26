# Bengaluru lakes water map: data, method and rebuild

Measured on 26 December 2026. 49 lakes of 25 acres or more (KSRSAC outline) inside the five city corporations.

## Files
- `Bengaluru_Lakes_Heat_Map_Design_v2.md`: the design followed
- `lakes_results.csv`: one row per lake; `water_YYYY` and `green_YYYY` are % of lake area, January to March
- `site/`: the map page; run `python3 -m http.server` inside it and open the address shown
- `scripts/`: processing, in this order: `overture.py` (water, divisions, buildings), `ovroads.py`, `scenes.py`, `fetch.py`, `readks.py`, `ksmatch.py`, `kslakes.py`, `analyse.py`, `bld.py`, `dem.py`, `late.py`, `extra.py`, `cross.py`, `val.py`, `build.py full`. They are working scripts: the city-corporation file and lake candidate file were made in short steps between them, so this is not yet a one-command rebuild.

## Data
| Data | Source | Licence |
|---|---|---|
| Sentinel-2 L2A | AWS open data, sentinel-cogs | Free, full and open; Copernicus Sentinel legal notice |
| Lake outlines | KSRSAC lakes and tanks, through OpenCity (`2556496f-….kml`) | **Not confirmed.** The dataset page could not be opened automatically. OpenCity's FAQ says data is ODbL unless stated otherwise, asks for credit, and asks journalism users to email opencity@oorvani.in |
| Lake names, roads, drains, boundaries, buildings | Overture Maps 2026-12-16 (OpenStreetMap, Google, Microsoft) | ODbL; Google Open Buildings CC BY 4.0 |
| Terrain | Copernicus DEM GLO-30 Public | Free for the public under the Copernicus licence |
| Rainfall | NOAA GHCN daily IN009010100 | CC0 1.0 |
| Water history | JRC Global Surface Water 1984-2021 | No restriction on use; credit "Source: EC JRC/Google" and cite Pekel et al. 2016 |
| Cross-check | ESA WorldCover 2021 v200 | CC BY 4.0 |

Licences checked on 26 December 2026 from docs.overturemaps.org/attribution, registry.opendata.aws, the Earth Engine catalogue page for JRC, and opencity.in/faqs.

## Checks
- 90 points labelled by eye (by Claude, from the same 10 m images, computed class hidden, points inside the earlier OpenStreetMap outlines): 17 wrong, 19% (95% range 12-28%). Water against not-water: 7 wrong.
- 2021 water against ESA WorldCover: 93% of pixels agree, kappa 0.82.
- Not done: high-resolution imagery check, site visit, radar check and field check

`lakes_results_osm_outlines.csv` keeps the first results, made with the OpenStreetMap outlines.
