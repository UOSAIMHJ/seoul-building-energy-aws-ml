```python
import json
import os
import boto3
from datetime import datetime

s3 = boto3.client("s3")
BUCKET_NAME = os.environ.get("S3_BUCKET", "seoul-building-energy-datalake")


def calculate_eui(electricity_kwh: float, gas_kwh: float, area_m2: float) -> float:
    """Calculate Energy Use Intensity (EUI, kWh/m2)."""
    if area_m2 <= 0:
        return 0.0
    return round((electricity_kwh + gas_kwh) / area_m2, 2)


def lambda_handler(event, context):
    """Preprocess municipal building energy records and upload NDJSON to Amazon S3."""
    raw_records = event.get(
        "records",
        [
            {
                "building_id": "11230-1001",
                "district": "동대문구",
                "usage": "공동주택",
                "built_year": 1994,
                "area_m2": 3200.0,
                "electricity_kwh": 42000.0,
                "gas_kwh": 28000.0,
                "avg_temp_c": 27.5,
            },
            {
                "building_id": "11230-1002",
                "district": "동대문구",
                "usage": "업무시설",
                "built_year": 2018,
                "area_m2": 4500.0,
                "electricity_kwh": 38000.0,
                "gas_kwh": 12000.0,
                "avg_temp_c": 27.5,
            },
            {
                "building_id": "11680-2001",
                "district": "강남구",
                "usage": "업무시설",
                "built_year": 1989,
                "area_m2": 5000.0,
                "electricity_kwh": 115000.0,
                "gas_kwh": 41000.0,
                "avg_temp_c": 28.1,
            },
        ],
    )

    processed_lines = []
    timestamp = datetime.utcnow().strftime("%Y-%m-%d")

    for rec in raw_records:
        eui = calculate_eui(
            rec["electricity_kwh"], rec["gas_kwh"], rec["area_m2"]
        )
        building_age = datetime.utcnow().year - rec["built_year"]

        processed_rec = {
            "date": timestamp,
            "building_id": rec["building_id"],
            "district": rec["district"],
            "usage": rec["usage"],
            "built_year": rec["built_year"],
            "building_age": building_age,
            "area_m2": rec["area_m2"],
            "electricity_kwh": rec["electricity_kwh"],
            "gas_kwh": rec["gas_kwh"],
            "eui": eui,
            "avg_temp_c": rec["avg_temp_c"],
        }
        processed_lines.append(json.dumps(processed_rec, ensure_ascii=False))

    s3_key = f"processed/year={timestamp[:4]}/data_{timestamp}.json"
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=s3_key,
        Body="\n".join(processed_lines).encode("utf-8"),
        ContentType="application/json",
    )

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "ETL completed successfully",
                "s3_key": s3_key,
                "record_count": len(processed_lines),
            },
            ensure_ascii=False,
        ),
    }
