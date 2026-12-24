# Provenance

Where every input came from, how the output was made, and how to check it. Written 16 Dec 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 33 steps, 1938–2026, each with its sources (title and link). Written by hand from the articles linked in it, read 16 Dec 2026 | 16 Dec 2026 | `06528a732a9ac287deffe8eb0fd2a9fc16b801c2c935089404ae426421751c0a` |
| `data/flows.csv` | 38 lines: route, evidence tier, war | 16 Dec 2026 | `8f5d874018b3b4846fc2d2b0a160885547ccd9abd7f8e70581d51d1d7ae5f3da` |
| `data/places.csv` | 41 places. Countries marked by their capitals; fronts and provinces approximate (see the note column) | 16 Dec 2026 | `9044f778224107f23ddbe71106f47b2a4a0b28744256ba263d1c92b6eab1cdcb` |
| `data/overture_plant.csv` | Overture Maps buildings, release `2026-11-18.0`, a 3 x 3 km box around the plant | 16 Dec 2026 | `fc786831ff2a2977377d0f1bcbcdc316e402ddfaa900cd836dd97ae4f9421442` |
| `data/plant_boundary.geojson` | Plant outline, OpenStreetMap relation 23093542 (API `relation/23093542/full`) | 17 Dec 2026 | `ec7c30bc7e2d7858e191ded2fcd63b669155f6ada0a17ed4de3d8b55883e49d8` |

The plant's outline is OpenStreetMap relation 23093542, "Прва Искра" (two blocks, 16 and 41 ha; tagged
damaged by explosion, 12 Dec 2026), © OpenStreetMap contributors, ODbL. Block names A and B follow
Wikimedia Commons File:Map_of_Prva_iskra.svg (ImStevan, CC BY-SA 4.0). The plant's marker is at
44.65741 N, 20.25652 E, the area-weighted center of blocks A and B together (it falls in the west half of block A). Only Overture buildings whose center lies inside the outline
are drawn (227 of 3,526); the rest of the 3 x 3 km box is the village.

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
| `data.js` | `2994021804b946501c707727c3642aca592c34fc19f2c2de4c89921fa2520947` |

## 3D models (models/)

- f16.glb, b52.glb, tomahawk.glb: Savage archive (Naval Postgraduate School), Web3D open-source (BSD-style)
  license; converted by tools/x3d_to_glb.py. Notice in models/LICENSE-savage.txt.
- b2.glb: built by tools/b2_glb.py from an outline traced off the public-domain US Army three-view drawing
  (Wikimedia Commons, File:NORTHROP_B-2.png). Not a scale replica.
- drone.glb: built by tools/drone_glb.py, a generic quadcopter drawn by this project with no source drawing.
  It stands for "a drone": the type over Barič in 2026 is unpublished.
- Types are representative of each base; which aircraft struck Barič is unpublished.

## Video (media/)

- nato-1999-04-25-guncamera.mp4: US Department of Defense gun-camera video "Baric Explosives Plant,
  25 April 1999" (public domain, US government work), from FAS https://irp.fas.org/imint/990425d.mpeg
  (listed at https://irp.fas.org/imint/kosovo-01-04.htm). Converted from MPEG-1 to MP4 with macOS avconvert;
  nothing else changed. 18.5 s, 290 x 240.

## Satellite pictures (media/s2-*.png)

Copernicus Sentinel-2 Level-2A scenes from the Earth Search STAC (Element 84,
https://earth-search.aws.element84.com/v1), read from the public sentinel-cogs bucket on AWS. Scenes, tile 34TDQ:
S2C_34TDQ_20261201_0_L2A (1 Dec, before), S2A_34TDQ_20261213_0_L2A (13 Dec, 09:38 UTC),
S2C_34TDQ_20261214_0_L2A (14 Dec). Picked because the scene classification (SCL) over the plant read
clear (13, 14 Dec) or snow (1, 9 Dec); 16 Dec was thin cirrus, 23 Dec cloud.

Each clip: `gdalwarp -t_srs EPSG:4326 -te 20.238 44.647 20.276 44.668 -tr 0.0001 0.0001 -r bilinear` (GDAL, macOS).
- natural: the scene's TCI (true color) band set, unchanged.
- heat: B12, B11, B8A as red, green, blue, stretched 200 to 5000 to 1 to 255. B12 at the plant reached 15,045 on
  13 Dec against at most 5,160 on 1 Dec and 3,898 on 14 Dec: active fire on 13 Dec only.
The page lays them on the map in that same rectangle (SAT_RECT in index.html). Contains modified Copernicus
Sentinel data 2026.
