# Provenance

Where every input came from, how the output was made, and how to check it. Written 16 Dec 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 33 steps, 1938–2026, each with its sources (title and link). Written by hand from the articles linked in it, read 16 Dec 2026 | 16 Dec 2026 | `06528a732a9ac287deffe8eb0fd2a9fc16b801c2c935089404ae426421751c0a` |
| `data/flows.csv` | 38 lines: route, evidence tier, war | 16 Dec 2026 | `8f5d874018b3b4846fc2d2b0a160885547ccd9abd7f8e70581d51d1d7ae5f3da` |
| `data/places.csv` | 41 places. Countries marked by their capitals; fronts and provinces approximate (see the note column) | 16 Dec 2026 | `9044f778224107f23ddbe71106f47b2a4a0b28744256ba263d1c92b6eab1cdcb` |
| `data/overture_plant.csv` | Overture Maps buildings, release `2026-11-18.0`, a 3 x 3 km box around the plant | 16 Dec 2026 | `fc786831ff2a2977377d0f1bcbcdc316e402ddfaa900cd836dd97ae4f9421442` |
| `data/plant_boundary.geojson` | Plant outline, OpenStreetMap relation 23093542, eastern ring, split along the creek into blocks A and B | 25 Dec 2026 | `53a7d2b23fa85a7f13f986827b0f412f420c97bf12fb054f4d68984f5db52624` |
| `data/berms.csv` | 20 stores inside their own earth walls (23 footprints), numbered n: Overture ids, marked by eye on satellite pictures | 25 Dec 2026 | `f948b201522ed6e1421f941e56511b85d24ac99f9784fc1eee79f628870250af` |
| `data/stores.geojson` | The known stores without earth walls: T3 (Overture footprint nearest its inferred point) and the container yard (box round the container rows, Esri World Imagery, Maxar 6 Mar 2025), marked by eye | 25 Dec 2026 | `6e912031cf83e62b5dc9b56d26fb048bd4cb7b61f0cc0bc16e22504d5e59dd45` |

The plant's outline is the larger, eastern ring of OpenStreetMap relation 23093542, "Прва Искра" (tagged
damaged by explosion, 12 Dec 2026), © OpenStreetMap contributors, ODbL. Corrected 2026-12-25 after review by
BIRN's Radmilo: the relation's western ring (16 ha) is a neighboring plant, not Prva Iskra, and dropped; the
eastern ring (40.5 ha) holds both blocks. It is split along the creek that crosses it, traced by eye on Esri
World Imagery: block B west of the creek (18.7 ha), block A east of it (21.8 ha). A was BIRN's Plant A
(containers, dryer T3), so it is the east half. The plant's marker is its center, 44.65724 N, 20.25892 E. Only
Overture buildings whose center lies inside the outline are drawn (213 of 3,526); the rest of the box is the village.

Belgrade's planning portal (Direkcija za građevinsko zemljište i izgradnju Beograda, gis.beoland.com, ArcGIS
service DKP_RGZ_UTM: the national cadastre's parcels and buildings, from the Republic Geodetic Authority; marked
for information only) was read on 2026-12-25 for the 3.2 x 1.6 km around the plant: 987 parcels, 979 buildings.
Not used for the map: it has 67 buildings inside the plant against Overture's 213, no parcels over block A, and no
line between the blocks. Its parcel lines confirm the plant's western fence. Its 3D buildings cover central
Belgrade only.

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
| `data.js` | `16c466e2bcabdc2b2a4064016d616c779ac5bd760789f0e8ca876575e719bd4d` |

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

## Archive pictures of the container yard (February 2026 step)

Esri World Imagery Wayback releases 46399, 27982 and 49999, loaded live as tiles over the plant only. Capture dates
from each release's metadata layer (30 cm level) at 44.6565 N, 20.258 E: Maxar 28 October 2022, Maxar 9 July 2024,
Maxar/Vantor 6 March 2025. No later capture of the plant is in the archive as of the 2026-12-17 release. BIRN's own
Google Earth pictures (October 2024, February 2026) are not copied: its article is framed in the panel.

## Causes of the other plants' blasts (incidents.csv `cause`)

accident, sabotage (suspected), attack (suspected) or empty (none given), as the row's own sources state it:
16 accidents, 2 suspected sabotage (EMCO, Karnobat 2022 and Tsareva Livada 2026), 18 none given; Barič 2026: attack.

## Distance rules and the village (2026-12-24)

- Rule: Pravilnik o zaštiti na radu pri izradi eksploziva i baruta i manipulisanju eksplozivima i barutima, Sl. list SFRJ 55/1969, amended 2021 (consolidated text, Pravno-informacioni sistem RS). Table 1b: outside the fence, to inhabited buildings, 1,200 m at 50,000 kg (the table's largest row); halved behind an earth embankment. Art. 13: measured between the nearest outer walls. Art. 30: outer fence at least 50 m from hazardous buildings; no construction in a 100 m strip around it. Dates (from the text's header and art. 416): signed by the Federal Council for Labor on 12 Nov 1969, published in Sl. list SFRJ 55 on 25 Dec 1969, in force on the eighth day after; the 1969 step uses the publication date.
- Applied: 1,200 m from the edges of the known stores without earth walls (data/stores.geojson, art. 13): dryer T3 (about 100 t, no embankment reported; its walls are not mapped, so the Overture footprint 5 m from its inferred point stands for it) and the container yard beside it, where inspectors found explosive over the limit, some in the open (the box round the container rows on the March 2025 picture). Which other buildings held explosive, and how much, is not known: any unwalled store elsewhere would need its own 1,200 m, and a walled store under 50 t a shorter distance than 600 m. The counts are therefore a minimum, and the page says so. Measured from the yard's edges, the 1,200 m zone holds every building within 600 m of a walled store, so the yellow zone adds none (it was 31 when 1,200 m was measured from T3's point alone). 600 m from each store inside its own earth walls, measured from its footprint (data/berms.csv): 20 buildings, 12 in block B and 8 in block A (one building has three footprints, another two), numbered west to east, block B first, marked by eye on Esri World Imagery (2026-12-25) and checked against Belgrade's planning portal imagery; one has no Overture footprint and is a 14 x 10 m box at its center. BIRN's Radmilo: berms surround single buildings, none the whole plant (this replaces a 600 m circle round all of block B). The 1969 step opens rule 3 with a look straight down on the plant over Esri World Imagery, the 20 stores outlined and numbered, the 600 m line not yet drawn, so readers can check each one (added for BIRN's review); after 1969 the outlines show wherever the plant's other geometry does. The zone's outline is traced on an 8 m grid (`tools/build.py`, `berm_rings`). Buildings: Overture 2026-11-18 footprints outside the plant (data/overture_plant.csv); a footprint counts if any corner is within the distance. Counts are footprints, sheds and garages included.
- Record box: complaints by the plant (storage, since 2014: Odgovornost; 2018: RTV via BIRN) kept apart from inspectors' findings (October 2025: BIRN; January and March 2026 orders: Blic via B92 and Mondo).
- Built-up land over time: GHSL GHS-BUILT-S R2023A (JRC, CC BY 4.0), 100 m, Mollweide, epochs 1975-2020 (2025 and 2030 are projections, not used). Clipped from the cloud-optimized GeoTIFFs in the AWS jrc-ghsl bucket by tools/fetch_ghsl.sh (JRC's own server was down until 4 January 2027) into data/ghsl_built.csv. A square counts inside a distance by its center. Estimates from satellite pictures; coarse at this scale.

## Narration and closing video

- Voice-over: script in `data/narration.csv`, written from the step cards; voiced with macOS system voices (English: Ava (Premium); Serbian: Lana, a Croatian voice, as macOS has no Serbian voice) by `tools/narrate.py`. In Serbian the app uses the device's own Serbian voice when it has one. Synthetic voices, not people.
- Closing video (English only): N1, "In Serbia, students aren't just marching: they are fighting for core principles of democracy" (YouTube SFh8DX8CQSI), embedded, not copied.
- The 100 m strip's outline is traced on a 4 m grid round both blocks' fences (`tools/build.py`, `strip_ring`); the building counts use the same 100 m rule.
