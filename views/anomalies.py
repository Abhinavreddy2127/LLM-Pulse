import streamlit as st
import pandas as pd
import plotly.express as px

from data_loader import load_data
from anomaly_detection import detect_anomalies, anomaly_summary

st.title("ML Anomaly Detection")

st.caption(
    "Intelligent detection of unusual LLM request behavior"
)

df, data_source = load_data()

# MINIMUM DATA REQUIREMENT

if len(df) < 20:

    st.warning(
        "At least 20 request records are required "
        "for anomaly detection."
    )

    st.metric("Available Records", len(df))

    st.stop()

# MODEL CONFIGURATION

st.subheader("Model Configuration")

c1, c2 = st.columns(2)

with c1:

    contamination = st.slider(
        "Expected Anomaly Percentage",
        min_value=1,
        max_value=20,
        value=5
    )

with c2:

    st.metric(
        "ML Algorithm",
        "Isolation Forest"
    )

st.caption(
    "Features: Input Tokens, Output Tokens and Latency"
)

# RUN MACHINE LEARNING MODEL

with st.spinner("Analyzing request behavior..."):

    anomaly_df = detect_anomalies(
        df,
        contamination=contamination / 100
    )

summary = anomaly_summary(anomaly_df)

# ANOMALY METRICS

st.divider()

st.subheader("Detection Results")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Total Requests",
    summary["total"]
)

m2.metric(
    "Normal Requests",
    summary["normal"]
)

m3.metric(
    "Detected Anomalies",
    summary["anomalies"]
)

m4.metric(
    "Anomaly Rate",
    f"{summary['anomaly_rate']:.2f}%"
)

if summary["anomalies"] > 0:

    st.warning(
        f"{summary['anomalies']} unusual requests detected."
    )

else:

    st.success("No anomalies detected.")

# ANOMALY VISUALIZATION

st.divider()

st.subheader("Anomaly Visualization")

fig = px.scatter(
    anomaly_df,
    x="total_tokens",
    y="latency",
    color="anomaly",
    symbol="anomaly",
    hover_data=[
        "request_id",
        "model",
        "status",
        "anomaly_score"
    ],
    color_discrete_map={
        "Normal": "#6366F1",
        "Anomaly": "#EF4444"
    },
    title="Token Consumption vs Response Latency"
)

fig.update_traces(
    marker=dict(size=9)
)

st.plotly_chart(
    fig,
    width="stretch"
)

# ANOMALY DISTRIBUTION

left, right = st.columns(2)

with left:

    fig = px.pie(
        anomaly_df,
        names="anomaly",
        title="Anomaly Distribution",
        hole=0.5,
        color="anomaly",
        color_discrete_map={
            "Normal": "#6366F1",
            "Anomaly": "#EF4444"
        }
    )

    st.plotly_chart(fig, width="stretch")

with right:

    fig = px.histogram(
        anomaly_df,
        x="anomaly_score",
        color="anomaly",
        title="Anomaly Score Distribution",
        color_discrete_map={
            "Normal": "#6366F1",
            "Anomaly": "#EF4444"
        }
    )

    st.plotly_chart(fig, width="stretch")

# ANOMALIES OVER TIME

st.subheader("Anomaly Timeline")

fig = px.scatter(
    anomaly_df,
    x="timestamp",
    y="anomaly_score",
    color="anomaly",
    hover_data=["model", "latency"],
    color_discrete_map={
        "Normal": "#6366F1",
        "Anomaly": "#EF4444"
    },
    title="Anomaly Scores Over Time"
)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="#F59E0B"
)

st.plotly_chart(fig, width="stretch")

# ANOMALY RECORDS

st.divider()

st.subheader("Detected Anomaly Records")

anomalies = anomaly_df[
    anomaly_df["anomaly"] == "Anomaly"
].sort_values("anomaly_score")

columns = [
    "request_id",
    "timestamp",
    "model",
    "total_tokens",
    "latency",
    "status",
    "anomaly_score"
]

st.dataframe(
    anomalies[columns],
    width="stretch",
    hide_index=True
)

# EXPORT REPORTS

st.download_button(
    "Download Anomaly Report",
    anomalies.to_csv(index=False),
    file_name="anomaly_report.csv",
    mime="text/csv"
)

st.download_button(
    "Download Complete ML Analysis",
    anomaly_df.to_csv(index=False),
    file_name="ml_analysis.csv",
    mime="text/csv"
)

st.caption(
    "Anomalies represent statistically unusual behavior "
    "and do not necessarily indicate API failures."
)