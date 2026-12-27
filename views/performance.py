import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from data_loader import load_data

st.title("Advanced Analytics")

st.caption(
    "Statistical analysis of LLM performance, "
    "token consumption and operational efficiency"
)

df, data_source = load_data()

# STATISTICAL METRICS

st.subheader("Latency Statistics")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Mean Latency",
    f"{df['latency'].mean():.2f} s"
)

c2.metric(
    "Median Latency",
    f"{df['latency'].median():.2f} s"
)

c3.metric(
    "P95 Latency",
    f"{np.percentile(df['latency'], 95):.2f} s"
)

c4.metric(
    "P99 Latency",
    f"{np.percentile(df['latency'], 99):.2f} s"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Minimum Latency",
    f"{df['latency'].min():.2f} s"
)

c6.metric(
    "Maximum Latency",
    f"{df['latency'].max():.2f} s"
)

c7.metric(
    "Standard Deviation",
    f"{df['latency'].std(ddof=0):.2f} s"
)

c8.metric(
    "Error Rate",
    f"{(df['status'] == 'Failed').mean()*100:.2f}%"
)

st.divider()

# OPERATIONAL EFFICIENCY

st.subheader("Operational Efficiency")

input_tokens = df["input_tokens"].sum()
output_tokens = df["output_tokens"].sum()

efficiency = (
    output_tokens / input_tokens
    if input_tokens > 0 else 0
)

elapsed_minutes = (
    df["timestamp"].max() -
    df["timestamp"].min()
).total_seconds() / 60

throughput = (
    len(df) / elapsed_minutes
    if elapsed_minutes > 0 else None
)

e1, e2, e3 = st.columns(3)

e1.metric(
    "Token Efficiency",
    f"{efficiency:.2f}"
)

e2.metric(
    "Estimated Cost Per Request",
    f"${df['cost'].mean():.6f}"
)

e3.metric(
    "Requests Per Minute",
    f"{throughput:.2f}"
    if throughput is not None else "N/A"
)

st.divider()

# MODEL PERFORMANCE COMPARISON

st.subheader("Model Performance Comparison")

model_stats = df.groupby("model").agg(
    total_requests=("model", "size"),
    average_latency=("latency", "mean"),
    total_tokens=("total_tokens", "sum"),
    estimated_cost=("cost", "sum"),
    success_rate=(
        "status",
        lambda x: (x == "Success").mean() * 100
    )
).reset_index()

st.dataframe(
    model_stats.round(6),
    width="stretch",
    hide_index=True
)

left, right = st.columns(2)

with left:

    fig = px.bar(
        model_stats,
        x="model",
        y="average_latency",
        color="model",
        title="Average Latency by Model"
    )

    st.plotly_chart(fig, width="stretch")

with right:

    fig = px.bar(
        model_stats,
        x="model",
        y="estimated_cost",
        color="model",
        title="Estimated Cost by Model"
    )

    st.plotly_chart(fig, width="stretch")

st.divider()

# LATENCY DISTRIBUTION

st.subheader("Latency Distribution")

left, right = st.columns(2)

with left:

    fig = px.histogram(
        df,
        x="latency",
        color="model",
        nbins=30,
        title="Latency Histogram"
    )

    st.plotly_chart(fig, width="stretch")

with right:

    fig = px.box(
        df,
        x="model",
        y="latency",
        color="model",
        title="Latency Box Plot"
    )

    st.plotly_chart(fig, width="stretch")

st.divider()

# HOURLY TRAFFIC ANALYSIS

st.subheader("Hourly Traffic Analysis")

hourly = df.set_index("timestamp").resample("h").agg(
    requests=("model", "size"),
    average_latency=("latency", "mean"),
    total_tokens=("total_tokens", "sum"),
    estimated_cost=("cost", "sum")
).reset_index()

fig = px.line(
    hourly,
    x="timestamp",
    y="requests",
    markers=True,
    title="Hourly Request Volume"
)

st.plotly_chart(fig, width="stretch")

fig = px.line(
    hourly,
    x="timestamp",
    y="average_latency",
    markers=True,
    title="Hourly Average Latency"
)

st.plotly_chart(fig, width="stretch")

fig = px.area(
    hourly,
    x="timestamp",
    y="total_tokens",
    title="Hourly Token Consumption"
)

st.plotly_chart(fig, width="stretch")

st.divider()

# CORRELATION ANALYSIS

st.subheader("Correlation Analysis")

numeric_columns = [
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "latency",
    "cost"
]

if len(df) >= 2:

    correlation = df[numeric_columns].corr()

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Performance Correlation Heatmap"
    )

    st.plotly_chart(fig, width="stretch")

else:

    st.info(
        "At least two records are required "
        "for correlation analysis."
    )

# EXPORT ANALYTICS

st.divider()

st.subheader("Export Analytics Report")

st.download_button(
    "Download Model Performance Report",
    model_stats.to_csv(index=False),
    file_name="model_performance.csv",
    mime="text/csv"
)

st.download_button(
    "Download Hourly Analytics",
    hourly.to_csv(index=False),
    file_name="hourly_analytics.csv",
    mime="text/csv"
)