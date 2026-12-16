-- Overture buildings around the Prva Iskra - Namenska plant at Barič (a box about 3 x 3 km).
-- Run: duckdb < tools/fetch_buildings.sql   (writes data/overture_plant.csv)
LOAD spatial; LOAD httpfs; SET s3_region='us-west-2';
COPY (SELECT id, sources[1].dataset ds, height, num_floors, class, names.primary nm, ST_AsGeoJSON(geometry) g
 FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/type=building/*', hive_partitioning=1)
 WHERE bbox.xmin BETWEEN 20.240 AND 20.285 AND bbox.ymin BETWEEN 44.645 AND 44.672) TO 'data/overture_plant.csv' (HEADER);
