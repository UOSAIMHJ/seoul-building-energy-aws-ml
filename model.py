import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


def generate_sample_data() -> pd.DataFrame:
    """Generate sample Seoul building energy dataset for local testing."""
    np.random.seed(42)
    n_samples = 120

    districts = ["동대문구", "성북구", "강남구", "마포구", "서대문구"]
    usages = ["공동주택", "업무시설", "근린생활시설"]

    data = {
        "building_id": [f"B-{1000 + i}" for i in range(n_samples)],
        "district": np.random.choice(districts, n_samples),
        "usage": np.random.choice(usages, n_samples),
        "building_age": np.random.randint(3, 45, n_samples),
        "area_m2": np.random.uniform(500, 8000, n_samples).round(1),
        "avg_temp_c": np.random.uniform(25.0, 31.0, n_samples).round(1),
    }
    df = pd.DataFrame(data)

    base_eui = 12 + df["building_age"] * 0.25 + np.random.normal(0, 3, n_samples)
    df["eui"] = np.clip(base_eui, 5, 60).round(2)

    anomaly_idx = np.random.choice(n_samples, 8, replace=False)
    df.loc[anomaly_idx, "eui"] = (df.loc[anomaly_idx, "eui"] + np.random.uniform(18, 30, 8)).round(2)

    return df


def detect_anomalies_and_prioritize(df: pd.DataFrame) -> pd.DataFrame:
    """Detect energy anomalies via Isolation Forest and compute retrofit priority score."""
    features = ["building_age", "area_m2", "eui", "avg_temp_c"]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[features])

    model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
    df["anomaly_label"] = model.fit_predict(X_scaled)
    df["anomaly_score"] = -model.decision_function(X_scaled)

    norm_age = (df["building_age"] - df["building_age"].min()) / (
        df["building_age"].max() - df["building_age"].min()
    )
    norm_anom = (df["anomaly_score"] - df["anomaly_score"].min()) / (
        df["anomaly_score"].max() - df["anomaly_score"].min()
    )
    df["retrofit_priority_score"] = ((norm_anom * 0.7 + norm_age * 0.3) * 100).round(1)

    return df.sort_values("retrofit_priority_score", ascending=False)


if __name__ == "__main__":
    df_buildings = generate_sample_data()
    result_df = detect_anomalies_and_prioritize(df_buildings)

    top_10 = result_df[
        ["building_id", "district", "usage", "building_age", "eui", "retrofit_priority_score"]
    ].head(10)

    print("=== Green Retrofit Priority TOP 10 Buildings ===")
    print(top_10.to_string(index=False))

    result_df.to_csv("retrofit_priority_results.csv", index=False, encoding="utf-8-sig")
    print("\nSaved to 'retrofit_priority_results.csv'.")
