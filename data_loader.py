import pandas as pd
import streamlit as st

from database import fetch_llm_logs


def load_data():

    st.sidebar.header("Data Source")

    data_source = st.sidebar.radio(
        "Select Data Source",
        [
            "Simulated Data",
            "Live CSV Data",
            "PostgreSQL Live Data"
        ],
        key="shared_data_source"
    )

    try:

        if data_source == "Simulated Data":

            df = pd.read_csv("data/llm_logs.csv")

            st.sidebar.info("Simulated dataset")

        elif data_source == "Live CSV Data":

            df = pd.read_csv("data/live_logs.csv")

            st.sidebar.success("Live CSV connected")

        else:

            df = fetch_llm_logs()

            st.sidebar.success("PostgreSQL connected")

    except Exception as error:

        st.error(
            "Unable to load data: "
            + type(error).__name__
        )

        st.stop()

    if df.empty:

        st.warning("No request records available.")

        st.stop()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="mixed"
    )

    df = df.sort_values("timestamp")

    st.sidebar.metric(
        "Available Records",
        len(df)
    )

    models = st.sidebar.multiselect(
        "Select Models",
        df["model"].unique(),
        default=df["model"].unique(),
        key=f"shared_models_{data_source}"
    )

    df = df[df["model"].isin(models)].copy()

    if df.empty:

        st.warning("Please select at least one model.")

        st.stop()

    if st.sidebar.button("Refresh Data"):

        st.rerun()

    return df, data_source