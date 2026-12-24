# Barič: Eighty-Eight Years of Blasts

Every explosion reported at Serbia's Prva Iskra – Namenska explosives plant at Barič since 1938, on a 3D
globe and a timeline, with the warnings before December 2026 and, as lines, where investigative reporters and
officials say Serbian munitions went. Every step links its sources. Line style shows the evidence: solid on
the record, dashed investigative reporting, dotted alleged, inferred or unsourced.

Open `index.html` through a local server: `python3 -m http.server 8779 --bind 127.0.0.1`.
Data: edit `data/*.csv`, then `python3 tools/build.py`. See `PROVENANCE.md`.

Content warning: deaths.

## Method, in short

- **Record box:** years from the first record of each problem; the plant's own complaints (storage, 2014 and 2018) kept apart from inspectors' findings (October 2025; orders of January and March 2026).
- **Required distance:** 1969 rulebook (Sl. list SFRJ 55/1969, amended 2021), table 1b: 1,200 m from a building holding 50 t or more to inhabited buildings, halved behind an earth embankment; art. 30: no building within 100 m of the fence. Applied: 1,200 m from block A (dryer T3, no embankment reported), 600 m from block B (bermed), from the blocks' inferred positions (the rulebook measures wall to wall; the walls are not public).
- **Building count:** Overture footprints (2026-11-18; OpenStreetMap and Microsoft ML), outside the fence; inside if any corner is within the distance; counted once, strip first. Sheds and garages included.
- **Growth:** GHSL built-up surface R2023A (JRC, CC BY 4.0), 100 m squares, 1975–2020 (projections left out); a square counts by its center.
- **Reproduce:** `tools/fetch_buildings.sql`, `tools/fetch_ghsl.sh`, then `python3 tools/build.py`. Sources in `PROVENANCE.md`; the same method in the app's About panel.
