#!/bin/sh
# GHSL built-up surface (GHS-BUILT-S R2023A, JRC, CC BY 4.0): square meters of building in each 100 m cell,
# Mollweide (ESRI:54009), every five years 1975-2020 (2025 and 2030 are projections, left out). Read straight
# from the cloud-optimized GeoTIFFs on AWS (jrc-ghsl bucket): only the 4.5 km box around the plant is fetched.
# Writes data/ghsl_built.csv: year,x,y,m2 (cell centers, Mollweide meters; cells with no building left out).
# Run: sh tools/fetch_ghsl.sh
set -e
cd "$(dirname "$0")/.."
BOX="1640400 5305300 1645000 5300700"   # ulx uly lrx lry: about 2.2 km round dryer T3
OUT=data/ghsl_built.csv
echo "year,x,y,m2" > $OUT
for Y in 1975 1980 1985 1990 1995 2000 2005 2010 2015 2020; do
  U=/vsicurl/https://jrc-ghsl.s3.eu-central-1.amazonaws.com/ghs-built-s/r2023a/54009/100m/$Y/GHS_BUILT_S_E${Y}_GLOBE_R2023A_54009_100_V1_0.tif
  gdal_translate -q -projwin $BOX -of XYZ "$U" /vsistdout/ | awk -v y=$Y '$3 > 0 { printf "%s,%d,%d,%d\n", y, $1, $2, $3 }' >> $OUT
done
wc -l $OUT
