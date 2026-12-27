
import pandas as pd
import numpy as np


def calculate_metrics(df):

    metrics = {
        "mean_latency": df["latency"].mean(),

        "median_latency": df["latency"].median(),

        "p95_latency": np.percentile(
            df["latency"], 95
        ),

        "p99_latency": np.percentile(
            df["latency"], 99
        ),

        "std_latency": df["latency"].std(),

        "min_latency": df["latency"].min(),

        "max_latency": df["latency"].max(),

        "error_rate": (
            (df["status"] == "Failed").mean() * 100
        ),

        "cost_per_request": df["cost"].mean(),

        "token_efficiency": (
    df["output_tokens"].sum() /
    df["input_tokens"].sum()
    if df["input_tokens"].sum() > 0
    else 0
)
    }

    duration = (
        df["timestamp"].max() -
        df["timestamp"].min()
    ).total_seconds() / 60

    metrics["throughput"] = (
        len(df) / duration if duration > 0 else 0
    )

    return metrics


def model_analysis(df):

    result = df.groupby("model").agg(
        total_requests=("request_id", "count"),

        average_latency=("latency", "mean"),

        p95_latency=(
            "latency",
            lambda x: np.percentile(x, 95)
        ),

        total_tokens=("total_tokens", "sum"),

        total_cost=("cost", "sum"),

        success_rate=(
            "status",
            lambda x: (x == "Success").mean() * 100
        )
    )

    return result.reset_index().round(4)


def hourly_analysis(df):

    hourly = df.copy()

    hourly["hour"] = hourly["timestamp"].dt.floor("h")

    return hourly.groupby("hour").agg(
        requests=("request_id", "count"),
        average_latency=("latency", "mean"),
        total_tokens=("total_tokens", "sum"),
        total_cost=("cost", "sum")
    ).reset_index()


def correlation_analysis(df):

    columns = [
        "input_tokens",
        "output_tokens",
        "total_tokens",
        "latency",
        "cost"
    ]

    return df[columns].corr()
