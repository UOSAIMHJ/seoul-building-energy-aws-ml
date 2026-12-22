# Seoul Building Energy Anomaly Detection & Retrofit Priority Analysis

A serverless **AWS and Machine Learning pipeline** that ingests municipal building energy data (electricity, city gas, and building registry), detects energy consumption anomalies using **Isolation Forest**, and prioritizes aging buildings for **green retrofitting**.

## Architecture

```mermaid
flowchart LR
    A["Open Data APIs<br/>(Building Registry & Energy)"] -->|Scheduled ETL| B["AWS Lambda<br/>Preprocessing & EUI Calculation"]
    B -->|NDJSON / CSV| C["Amazon S3<br/>Data Lake"]
    C -->|SQL Aggregation| D["Amazon Athena<br/>District & Usage Analytics"]
    C -->|ML Input| E["Python (scikit-learn)<br/>Isolation Forest Anomaly Detection"]
    E -->|Output| F["Green Retrofit<br/>Priority Top 10 Report"]
