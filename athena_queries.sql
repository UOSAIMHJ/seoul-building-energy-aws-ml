-- 1. Create external table from S3 NDJSON files
CREATE EXTERNAL TABLE IF NOT EXISTS seoul_building_energy (
    date STRING,
    building_id STRING,
    district STRING,
    usage STRING,
    built_year INT,
    building_age INT,
    area_m2 DOUBLE,
    electricity_kwh DOUBLE,
    gas_kwh DOUBLE,
    eui DOUBLE,
    avg_temp_c DOUBLE
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://seoul-building-energy-datalake/processed/';

-- 2. Aggregate average EUI and building age by district and usage
SELECT
    district,
    usage,
    COUNT(*) AS building_count,
    ROUND(AVG(eui), 2) AS avg_eui,
    ROUND(AVG(building_age), 1) AS avg_age
FROM seoul_building_energy
GROUP BY district, usage
ORDER BY avg_eui DESC;

-- 3. Top 10 aging buildings (25+ years) with highest EUI
SELECT
    building_id,
    district,
    usage,
    built_year,
    eui
FROM seoul_building_energy
WHERE building_age >= 25
ORDER BY eui DESC
LIMIT 10;
