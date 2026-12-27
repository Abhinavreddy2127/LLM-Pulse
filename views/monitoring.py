import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime
from streamlit_autorefresh import st_autorefresh

from data_loader import load_data

from alerts import (
    generate_alerts,
    alert_summary,
    store_alerts,
    generate_anomaly_alerts
)

from anomaly_detection import detect_anomalies
from database import fetch_alerts


st.title("Monitoring & Alerts")

st.caption(
    "Automatic performance monitoring and intelligent alerts"
)

# AUTOMATIC REFRESH

st.sidebar.header("Live Monitoring")

auto_refresh = st.sidebar.toggle(
    "Enable Automatic Refresh",
    value=False
)

if auto_refresh:

    refresh_interval = st.sidebar.selectbox(
        "Refresh Interval",
        [5, 10, 30, 60],
        index=2,
        format_func=lambda x: f"{x} seconds"
    )

    st_autorefresh(
        interval=refresh_interval * 1000,
        key="monitoring_refresh"
    )

    st.sidebar.success("Automatic refresh enabled")

# LOAD DATA

df, data_source = load_data()

st.caption(
    f"Last refreshed: {datetime.now():%H:%M:%S}"
)

# ALERT CONFIGURATION

st.subheader("Alert Configuration")

with st.expander(
    "Configure Monitoring Thresholds",
    expanded=True
):

    c1, c2 = st.columns(2)

    with c1:

        latency_limit = st.slider(
            "Warning Latency (seconds)",
            1, 10, 5
        )

        critical_limit = st.slider(
            "Critical Latency (seconds)",
            11, 30, 10 + 1
        )

        error_limit = st.slider(
            "Maximum Error Rate (%)",
            1, 50, 10
        )

    with c2:

        token_limit = st.number_input(
            "Maximum Tokens Per Request",
            min_value=100,
            value=5000
        )

        request_cost_limit = st.number_input(
            "Maximum Estimated Request Cost ($)",
            min_value=0.001,
            value=0.01,
            format="%.3f"
        )

        daily_cost_limit = st.number_input(
            "Daily Estimated Budget ($)",
            min_value=0.01,
            value=1.0
        )

# MACHINE LEARNING ALERTS

enable_ml = st.toggle(
    "Enable ML-Based Anomaly Alerts",
    value=True
)

# GENERATE RULE-BASED ALERTS

alert_df = generate_alerts(
    df,
    latency_threshold=latency_limit,
    critical_latency=critical_limit,
    error_threshold=error_limit,
    token_threshold=token_limit,
    request_cost_threshold=request_cost_limit,
    daily_cost_threshold=daily_cost_limit
)

# GENERATE ML ALERTS

if enable_ml:

    if len(df) >= 20:

        anomaly_df = detect_anomalies(
            df,
            contamination=0.05
        )

        ml_alerts = generate_anomaly_alerts(
            anomaly_df
        )

        alert_df = pd.concat(
            [alert_df, ml_alerts],
            ignore_index=True
        )

    else:

        st.info(
            "ML alerts require at least 20 request records."
        )

# ALERT SUMMARY

summary = alert_summary(alert_df)

st.divider()

st.subheader("Monitoring Overview")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Total Alerts",
    summary["total"]
)

m2.metric(
    "Critical Alerts",
    summary["critical"]
)

m3.metric(
    "Warnings",
    summary["warning"]
)

m4.metric(
    "ML Alerts",
    (alert_df["type"] == "ML Anomaly Detected").sum()
)

# SYSTEM STATUS

if summary["critical"] > 0:

    st.error("Critical alerts detected in selected data.")

elif summary["warning"] > 0:

    st.warning("Performance warnings detected.")

else:

    st.success("No alerts detected in selected data.")

# ALERT VISUALIZATIONS

if not alert_df.empty:

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            alert_df,
            names="severity",
            title="Alert Severity Distribution",
            hole=0.5,
            color="severity",
            color_discrete_map={
                "Critical": "#EF4444",
                "Warning": "#F59E0B"
            }
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        alert_types = (
            alert_df["type"]
            .value_counts()
            .rename_axis("type")
            .reset_index(name="count")
        )

        fig = px.bar(
            alert_types,
            x="count",
            y="type",
            orientation="h",
            title="Alerts by Category",
            color_discrete_sequence=["#818CF8"]
        )

        st.plotly_chart(fig, width="stretch")

# ALERT RECORDS

st.divider()

st.subheader("Detected Alerts")

severity_filter = st.selectbox(
    "Filter by Severity",
    ["All", "Critical", "Warning"]
)

if severity_filter == "All":

    filtered_alerts = alert_df.copy()

else:

    filtered_alerts = alert_df[
        alert_df["severity"] == severity_filter
    ].copy()

filtered_alerts = filtered_alerts.sort_values(
    "timestamp",
    ascending=False
)

st.dataframe(
    filtered_alerts,
    width="stretch",
    hide_index=True
)

st.download_button(
    "Download Alert Report",
    filtered_alerts.to_csv(index=False),
    file_name="alert_report.csv",
    mime="text/csv"
)

# PERSISTENT POSTGRESQL ALERT HISTORY

st.divider()

st.subheader("Persistent Alert History")

if data_source == "PostgreSQL Live Data":

    try:

        store_alerts(alert_df)

        history = fetch_alerts()

        st.success("PostgreSQL alert storage connected")

        h1, h2, h3 = st.columns(3)

        h1.metric(
            "Stored Alerts",
            len(history)
        )

        h2.metric(
            "Stored Critical Alerts",
            (history["severity"] == "Critical").sum()
        )

        h3.metric(
            "Stored Warnings",
            (history["severity"] == "Warning").sum()
        )

        st.dataframe(
            history,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download Complete Alert History",
            history.to_csv(index=False),
            file_name="alert_history.csv",
            mime="text/csv"
        )

    except Exception as error:

        st.error(
            "Alert storage failed: "
            + type(error).__name__
        )

else:

    st.info(
        "Select PostgreSQL Live Data to permanently store alerts."
    )

st.caption(
    "LLM Pulse | Intelligent Monitoring Engine"
)