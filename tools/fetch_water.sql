-- Overture water polygons (the Sava, ponds) around the plant, to leave water out of the land area the
-- creep step's shares are taken of. Lines (streams drawn as lines) are left out: they have no area.
-- Run: duckdb < tools/fetch_water.sql   (writes data/water.csv)
LOAD spatial; LOAD httpfs; SET s3_region='us-west-2';
COPY (SELECT id, subtype, class, names.primary nm, ST_AsGeoJSON(geometry) g
 FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=base/type=water/*', hive_partitioning=1)
 WHERE bbox.xmax >= 20.215 AND bbox.xmin <= 20.305 AND bbox.ymax >= 44.630 AND bbox.ymin <= 44.685
   AND ST_GeometryType(geometry) IN ('POLYGON', 'MULTIPOLYGON')) TO 'data/water.csv' (HEADER);
