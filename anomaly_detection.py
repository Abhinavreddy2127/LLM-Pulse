
import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_anomalies(df, contamination=0.05):

    data = df.copy()

    # Select features for machine learning
    features = [
        "input_tokens",
        "output_tokens",
        "latency"
    ]

    X = data[features]

    # Create Isolation Forest model
    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42
    )

    # Train model and generate predictions
    data["prediction"] = model.fit_predict(X)

    # Calculate anomaly score
    data["anomaly_score"] = model.decision_function(X)

    # Convert predictions into readable labels
    data["anomaly"] = data["prediction"].map({
        1: "Normal",
        -1: "Anomaly"
    })

    return data


def anomaly_summary(df):

    total = len(df)

    anomalies = (df["anomaly"] == "Anomaly").sum()

    normal = (df["anomaly"] == "Normal").sum()

    anomaly_rate = (
        anomalies / total * 100 if total > 0 else 0
    )

    return {
        "total": total,
        "anomalies": anomalies,
        "normal": normal,
        "anomaly_rate": anomaly_rate
    }
