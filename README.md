## Seoul Building Energy Anomaly Detection & Retrofit Priority Analysis

A serverless **AWS and Machine Learning pipeline** that ingests municipal building energy data (electricity, city gas, and building registry), detects energy consumption anomalies using **Isolation Forest**, and prioritizes aging buildings for **green retrofitting**.

Technical Deep Dive (English)
1. Problem Statement & Motivation
Buildings account for a substantial portion of urban greenhouse gas (GHG) emissions. Achieving urban carbon neutrality requires not only strict standards for new construction but also energy-efficiency retrofits (green retrofitting) for aging existing buildings. However, due to limited public budgets, municipalities need a data-driven methodology to objectively identify where interventions will yield the highest impact.

2. Data Pipeline & Serverless Architecture (AWS)
Ingestion & ETL (lambda_function.py): Uses AWS Lambda to preprocess raw building registry and utility records (electricity and city gas), computes Energy Use Intensity (EUI, kWh/m²) by normalizing total energy consumption against gross floor area alongside building age, serializes records into newline-delimited JSON (NDJSON), and writes partitioned objects (processed/year=YYYY/) to Amazon S3 via boto3.

Data Lake & SQL Analytics (athena_queries.sql): Defines an external table schema over the S3 prefix using Amazon Athena with org.openx.data.jsonserde.JsonSerDe, executing serverless SQL aggregations to compute district-level and usage-based average EUI and identify aging buildings (25+ years) exhibiting excessive energy intensity.

3. Machine Learning & Priority Scoring (model.py)
Feature Engineering & Scaling: Selects four core numerical features (building_age, area_m2, eui, avg_temp_c) and standardizes them using StandardScaler so distance and split criteria are scale-invariant.

Anomaly Detection (Isolation Forest): Trains an unsupervised Isolation Forest (n_estimators=100, contamination=0.1) to isolate buildings whose energy consumption deviates abnormally from peers of comparable size, age, and ambient temperature.

Composite Retrofit Priority Score: Converts the raw anomaly score and building age into min-max normalized indices and computes a weighted priority score (0–100 scale): Priority Score = (0.7 * Normalized Anomaly Score + 0.3 * Normalized Building Age) * 100. This balances immediate energy waste (70%) with structural aging (30%) to output the Top 10 Green Retrofit Priority Buildings as a CSV report (retrofit_priority_results.csv).

# 서울시 건물 에너지 과소비 탐지 및 리모델링 우선순위 분석
지자체의 건물 에너지 데이터(전기, 도시가스, 건축물대장)를 수집하고, Isolation Forest 모델을 활용해 에너지 소비 이상치를 탐지하며, 그린 리모델링이 시급한 노후 건물의 우선순위를 도출하는 서버리스 AWS 및 머신러닝 파이프라인입니다.

기술 상세 설명
1. 문제 정의 및 기획 배경
건물은 도시 온실가스(GHG) 배출량의 상당 비중을 차지합니다. 도시의 탄소중립을 달성하기 위해서는 신축 건물에 대한 엄격한 기준뿐만 아니라, 기존 노후 건축물의 에너지 효율 개선(그린 리모델링)이 필수적입니다. 하지만 공공 예산이 한정되어 있기 때문에, 지자체는 어디에 정책을 투입해야 가장 큰 효과를 볼 수 있는지 객관적으로 식별할 수 있는 데이터 기반 방법론이 필요합니다.

2. 데이터 파이프라인 및 서버리스 아키텍처 (AWS)

수집 및 ETL (lambda_function.py): AWS Lambda를 사용해 원본 건축물대장 및 유틸리티(전기·도시가스) 데이터를 전처리하고, 총 에너지 사용량을 연면적으로 나눈 EUI(단위면적당 에너지 사용량, kWh/m²)와 건물 노후도를 계산합니다. 이후 레코드를 줄바꿈으로 구분된 JSON(NDJSON) 형식으로 직렬화하여, boto3를 통해 Amazon S3의 파티션 경로(processed/year=YYYY/)에 저장합니다.

데이터 레이크 및 SQL 분석 (athena_queries.sql): Amazon Athena와 org.openx.data.jsonserde.JsonSerDe를 사용해 S3 경로 위에 외부 테이블 스키마를 정의합니다. 이를 통해 서버리스 SQL 집계를 실행하여 자치구 및 용도별 평균 EUI를 계산하고, 에너지 집약도가 과도하게 높은 25년 이상 노후 건물을 식별합니다.

3. 머신러닝 및 우선순위 스코어링 (model.py):

피처 엔지니어링 및 스케일링: 4개의 핵심 수치형 변수(building_age, area_m2, eui, avg_temp_c)를 선택하고, 거리 및 분할 기준이 스케일에 영향을 받지 않도록 StandardScaler로 표준화합니다.

이상 탐지 (Isolation Forest): 비지도 학습 모델인 Isolation Forest(n_estimators=100, contamination=0.1)를 학습시켜, 비슷한 규모·노후도·기온 조건의 다른 건물들에 비해 에너지 소비량이 비정상적으로 벗어나는 건물을 분리해 냅니다.

복합 리모델링 우선순위 점수: 원본 이상치 점수와 건물 노후도를 최소-최대(Min-Max) 정규화 지표로 변환한 뒤, 가중 우선순위 점수(0~100점 척도)를 계산합니다: 우선순위 점수 = (0.7 * 정규화된 이상치 점수 + 0.3 * 정규화된 건물 노후도) * 100. 이는 당장의 에너지 낭비(70%)와 구조적 노후화(30%)의 균형을 맞춘 것으로, 그린 리모델링 우선순위 TOP 10 건물을 CSV 리포트(retrofit_priority_results.csv)로 출력합니다.

4. 기술 스택

클라우드 및 데이터 엔지니어링: AWS Lambda, Amazon S3, Amazon Athena, boto3

데이터 사이언스 및 ML: Python, pandas, numpy, scikit-learn (StandardScaler, Isolation Forest)

도메인: 도시공학(저탄소 도시계획, 정책 우선순위 산정), 건축공학(BEMS, EUI, 그린 리모델링)

4. Tech Stack
Cloud & Data Engineering: AWS Lambda, Amazon S3, Amazon Athena, boto3

Data Science & ML: Python, pandas, numpy, scikit-learn (StandardScaler, Isolation Forest)

Domain: Urban Engineering (Low-Carbon Urban Planning, Policy Prioritization), Architectural Engineering (BEMS, EUI, Green Retrofitting)



## Architecture

```mermaid
flowchart LR
    A["Open Data APIs<br/>(Building Registry & Energy)"] -->|Scheduled ETL| B["AWS Lambda<br/>Preprocessing & EUI Calculation"]
    B -->|NDJSON / CSV| C["Amazon S3<br/>Data Lake"]
    C -->|SQL Aggregation| D["Amazon Athena<br/>District & Usage Analytics"]
    C -->|ML Input| E["Python (scikit-learn)<br/>Isolation Forest Anomaly Detection"]
    E -->|Output| F["Green Retrofit<br/>Priority Top 10 Report"]

## Quick Start
pip install -r requirements.txt
python model.py
