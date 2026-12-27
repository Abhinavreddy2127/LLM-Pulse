import pandas as pd


def generate_alerts(
    df,
    latency_threshold=5,
    critical_latency=10,
    error_threshold=10,
    token_threshold=5000,
    request_cost_threshold=0.01,
    daily_cost_threshold=1.0
):

    alerts = []

    if df.empty:
        return pd.DataFrame(
            columns=["timestamp", "severity", "type", "message"]
        )

    def add_alert(timestamp, severity, alert_type, message):

        alerts.append({
            "timestamp": timestamp,
            "severity": severity,
            "type": alert_type,
            "message": message
        })

    for _, row in df.iterrows():

        timestamp = row["timestamp"]
        model = row["model"]

        # Latency alerts

        if row["latency"] > critical_latency:

            add_alert(
                timestamp,
                "Critical",
                "Critical Latency",
                f"{model}: {row['latency']:.2f} seconds"
            )

        elif row["latency"] > latency_threshold:

            add_alert(
                timestamp,
                "Warning",
                "High Latency",
                f"{model}: {row['latency']:.2f} seconds"
            )

        # Failed requests

        if row["status"] == "Failed":

            add_alert(
                timestamp,
                "Critical",
                "Request Failure",
                f"{model}: API request failed"
            )

        # Token consumption

        if row["total_tokens"] > token_threshold:

            add_alert(
                timestamp,
                "Warning",
                "High Token Usage",
                f"{row['total_tokens']} tokens consumed"
            )

        # Request cost

        if row["cost"] > request_cost_threshold:

            add_alert(
                timestamp,
                "Warning",
                "High Request Cost",
                f"Estimated cost: ${row['cost']:.6f}"
            )

    # Overall error rate

    error_rate = (
        (df["status"] == "Failed").mean() * 100
    )

    if error_rate > error_threshold:

        add_alert(
            df["timestamp"].max(),
            "Critical",
            "High Error Rate",
            f"Error rate: {error_rate:.2f}%"
        )

    # Daily cost monitoring

    daily_data = df.copy()

    daily_data["date"] = pd.to_datetime(
        daily_data["timestamp"]
    ).dt.date

    daily_cost = daily_data.groupby("date")["cost"].sum()

    for date, cost in daily_cost.items():

        if cost > daily_cost_threshold:

            add_alert(
                pd.Timestamp(date),
                "Critical",
                "Daily Budget Exceeded",
                f"Estimated daily cost: ${cost:.4f}"
            )

    alert_df = pd.DataFrame(
        alerts,
        columns=["timestamp", "severity", "type", "message"]
    )

    if not alert_df.empty:

        alert_df = alert_df.sort_values(
            "timestamp",
            ascending=False
        )

    return alert_df


def alert_summary(alert_df):

    return {
        "total": len(alert_df),
        "critical": (
            alert_df["severity"] == "Critical"
        ).sum(),
        "warning": (
            alert_df["severity"] == "Warning"
        ).sum()
    }
import hashlib
from database import save_alert


def store_alerts(alert_df):

    for _, row in alert_df.iterrows():

        identity = (
            f"{row['timestamp']}|"
            f"{row['severity']}|"
            f"{row['type']}|"
            f"{row['message']}"
        )

        alert_id = hashlib.sha256(
            identity.encode()
        ).hexdigest()

        record = {
            "alert_id": alert_id,
            "timestamp": row["timestamp"],
            "severity": row["severity"],
            "type": row["type"],
            "message": row["message"]
        }

        save_alert(record)


def generate_anomaly_alerts(anomaly_df):

    alerts = []

    anomalies = anomaly_df[
        anomaly_df["anomaly"] == "Anomaly"
    ]

    for _, row in anomalies.iterrows():

        alerts.append({
            "timestamp": row["timestamp"],
            "severity": "Warning",
            "type": "ML Anomaly Detected",
            "message": (
                f"Request {row['request_id']}: "
                f"{row['model']} - unusual behavior. "
                f"Latency: {row['latency']:.2f}s"
            )
        })

    return pd.DataFrame(
        alerts,
        columns=[
            "timestamp",
            "severity",
            "type",
            "message"
        ]
    )