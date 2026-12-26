# Design prompt v2: Bengaluru lakes water and threat map

Version 2, 26 December 2026. Replaces the first design. Changes follow the [review](https://claude.ai/artifact/HovG7RjR7vcLNDRvx8DSBT). Run one phase at a time.

## What changed from version 1

| Version 1 | Version 2 | Why |
|---|---|---|
| Any fall in water counts as loss | Register of lakes drained or desilted; these are shown as "under restoration" and not ranked | Hebbal and Nagawara were drained in February 2026 for desilting |
| Water or not water | Three classes: open water, green cover, bare bed | Weeds have covered 30–86% of Bellandur |
| Recharge score with 45% weight on AquiSite geology | Recharge "not assessed" until proper geology and well data are in hand | AquiSite geology has two values across the city |
| Persistent water adds 30% to recharge | Removed; shown separately | Silt or sewage can keep a lake full |
| One Top 20 list, 40/30/20/10 | Two measures, "how much it matters" and "how threatened it is" | The old formula counted water twice, in opposite directions |
| Scenario test on recharge weights | Scenario test on the final list, varying weights and data | The final list is what people will quote |
| Heat layer as default | Coloured lakes and circles sized by hectares changed | A heat layer paints land that has no lake |
| 20 lakes checked | At least 60 check points spread across classes, error rate published | Twenty clean checks still allow about 14% error |

## Role and goal

Build a public, interactive map that answers: **which major Bengaluru lakes have lost open water since 2017, which matter most, and which have building pressure around them?** Audience: residents, lake groups, journalists and city planners. No chat interface and no LLM calls.

## Rules

- Static page, no backend, no paid services. Python for processing.
- Never invent data. A layer that cannot be obtained is shown as "not assessed".
- Record source, URL, licence and access date in `DATA.md`.
- Indicative screening only; not a legal survey or a hydrogeological measurement.
- Never use the words dead, illegal or encroached for a lake without evidence shown beside them.
- Publishing the site or an article needs Prakash's approval.

## Scope

- **Area:** the five city corporations under the Greater Bengaluru Authority (717 sq km).
- **Major lake:** mapped outline of 25 acres or more. This is also a slab limit in the 2026 buffer law. With the KSRSAC outlines it gives 49 lakes (41 with the OpenStreetMap outlines used at first).
- **Period:** January to March of each year, 2017 to 2026. Call it "change since 2017", never the city's full history.

## Data

| Need | Source | Status |
|---|---|---|
| Lake outlines | KSRSAC lakes and tanks, through OpenCity | In use since 26 December 2026, from Prakash's download. A land-use map, not the revenue boundary; survey date not stated; no lake names |
| Lake names and matching | OpenStreetMap, through Overture Maps | In use |
| Surface classes | Sentinel-2 Level-2A, AWS open data | In use |
| Buildings | Overture Maps (OpenStreetMap, Google, Microsoft) | In use |
| Terrain | Copernicus DEM, 30 m | In use |
| Rainfall | NOAA GHCN daily, Bengaluru station | In use to 2024 |
| Longer history | JRC Global Surface Water, 1984–2021 | In use as context |
| Cross-check | ESA WorldCover 2021 | In use |
| Radar cross-check | Sentinel-1 | Not obtained: needs a paid AWS request or an Earth Engine account |
| Geology, lineaments, well levels | GSI, NRSC, CGWB | Not obtained |
| Proposed roads | LakeLens | Needs their permission |
| Drains | OpenStreetMap | Shown for context; not analysed |

## Phase 1: Surface history

1. Take up to six clear images a year from January to March and use the middle value for each pixel.
2. **Open water:** MNDWI or NDWI above 0, or dark in both infrared bands. **Green cover:** NDVI above 0.35. **Bare:** the rest.
3. Green cover may be floating weed, algal scum or grass on a dry bed. Satellite colour alone cannot separate them, so say so.
4. Change = average open water in 2024–2026 minus average in 2017–2019, in percentage points of lake area.
5. Repeat with stricter and looser limits. Call a change only if all three agree.
6. Show the previous year's rainfall and the middle value of all lakes beside each lake.
7. A lake is "lost water" only if the fall is 10 points or more **and** 2026 is still low.

## Phase 2: Buildings around the lake

1. Use the buffers in [Karnataka Act 19 of 2026](https://dpal.karnataka.gov.in/uploads/media_to_upload1771657513.pdf): 24 m above 25 to 100 acres, 30 m above 100 acres. Smaller slabs are as in version 1.
2. Pick the slab from the published revenue area where one is known, otherwise from the mapped area.
3. Measure building footprint in the old 30 m belt and in the new buffer. Move the outline by 5 m and 10 m and show the range.
4. Report buildings inside the KSRSAC outline only when they are more than 10 m from its edge, and say that they are not proof of encroachment.
5. The Act allows roads and utilities in the buffer with the Authority's approval. Say "building footprint in the belt", not "violation".

## Phase 3: How much a lake matters

1. For now: lake area and upstream catchment, half each. Label it "partial".
2. Recharge is added only when mapped geology and observed post-monsoon well levels are available, and only if the score agrees with the wells.

## Phase 4: How threatened it is

1. Rank on open water lost (Phase 1, step 7).
2. Show building footprint in the 30 m belt beside it, but do not rank on it. Moving the outline by 10 m changes the figure several times over, so it is too uncertain to order lakes by.
3. Proposed roads: "not assessed" until LakeLens agrees.

## Phase 5: Map

- Default view: lakes coloured by change, circles sized by hectares changed.
- Views: change since 2017, surface in any year, buildings in the belt, upstream catchment.
- Year slider that changes the satellite picture as well as the classes.
- Lake panel: yearly chart, latest look, buffer figures, restoration note, confidence.
- Shortlist: lakes that lost open water and are in the upper half on "how much it matters", with the share of 500 scenarios in which each stays there. Scenarios vary the weights, the class limits and the years compared.
- Works on a phone; "not assessed" layers are listed openly.

## Phase 6: Checks

- At least 60 points, spread equally over the three classes, labelled by eye without seeing the computed class. Publish the error rate.
- Compare with ESA WorldCover 2021.
- Every number traces to a script and a source.
- Before publication: a check by someone who knows the lakes on the ground.

## Phase 7: Publish, after approval

Repository with `README.md`, `DATA.md`, `METHOD.md`, scripts and outputs; hosting; article. The article's title must follow what the data supports.
