# Provenance

Where every input came from, how the output was made, and how to check it. Written 16 Dec 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 33 steps, 1938–2026, each with its sources (title and link). Written by hand from the articles linked in it, read 16 Dec 2026 | 16 Dec 2026 | `d12a6b439a5036ab3cf731773c3e728fbbd610058f5c33ef7843ac3f1a64f22e` |
| `data/flows.csv` | 38 lines: route, evidence tier, war | 16 Dec 2026 | `e48a0b804504a248edec70632aad23923491f7c27c528b4f419832f38c6e97d3` |
| `data/places.csv` | 41 places. Countries marked by their capitals; fronts and provinces approximate (see the note column) | 16 Dec 2026 | `1721a48404adf14b449f857a4146b416ddfd4400581bc494fd57f665fba8c817` |
| `data/overture_plant.csv` | Overture Maps buildings, release `2026-11-18.0`, a 3 x 3 km box around the plant | 16 Dec 2026 | `fc786831ff2a2977377d0f1bcbcdc316e402ddfaa900cd836dd97ae4f9421442` |

The plant is placed at the coordinates the English Wikipedia article on the 2026 explosions gives
(44.65694 N, 20.26194 E). OpenStreetMap marks the old Prva Iskra holding as a brownfield just west of it
(44.6573 N, 20.2593 E). The explosives plant's own buildings were not identified on imagery.

## Sources that could not be read or confirmed

- GlobalSecurity's Prva Iskra page refused automated reads (HTTP 403); its 1999 strike date (18–19 April) is
  taken from a search-result summary and shown beside Belgrade's own list.
- Serbian Wikipedia's export paragraph has no citation; its two cited news pages (Kurir Biznis, 24sedam) do not
  contain the figures. Shown dotted, as unsourced.
- A claim that the Wall Street Journal tied Barič's explosives to shells reaching Ukraine was not found; not used.
- The Times, as headlined on Klix.ba (16 tonnes for a Czech firm), was not found; not used.
- The FT's June 2024 article is paywalled; its figure is taken from Ukrinform and European Pravda's reports of it.

## Steps

```
duckdb < tools/fetch_buildings.sql      # data/overture_plant.csv (DuckDB v1.5.6)
python3 tools/build.py                   # data.js, with checks on places, dates, tiers and links
python3 tests/test_build.py              # the build refuses bad rows
```

Run on macOS with Python 3.13. The page loads CesiumJS 1.148.1 from jsDelivr with integrity hashes.

## Output

| File | SHA-256 at this writing |
|---|---|
| `data.js` | `854dff775c43111037277740d002fdd3a16e10bc3862715d6f22a631c2fcd020` |

## 3D models (models/)

- f16.glb, b52.glb, tomahawk.glb: Savage archive (Naval Postgraduate School), Web3D open-source (BSD-style)
  license; converted by tools/x3d_to_glb.py. Notice in models/LICENSE-savage.txt.
- b2.glb: built by tools/b2_glb.py from an outline traced off the public-domain US Army three-view drawing
  (Wikimedia Commons, File:NORTHROP_B-2.png). Not a scale replica.
- Types are representative of each base; which aircraft struck Barič is unpublished.

## Video (media/)

- nato-1999-04-25-guncamera.mp4: US Department of Defense gun-camera video "Baric Explosives Plant,
  25 April 1999" (public domain, US government work), from FAS https://irp.fas.org/imint/990425d.mpeg
  (listed at https://irp.fas.org/imint/kosovo-01-04.htm). Converted from MPEG-1 to MP4 with macOS avconvert;
  nothing else changed. 18.5 s, 290 x 240.
