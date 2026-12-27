import streamlit as st
import pandas as pd
from pathlib import Path


def load_data():

    st.sidebar.subheader("Data Source")

    data_source = "Simulated Data"

    st.sidebar.info("Public Cloud Demo")

    data_path = (
        Path(__file__).resolve().parent
        / "data"
        / "llm_logs.csv"
    )

    try:

        df = pd.read_csv(data_path)

    except Exception:

        st.error("Unable to load the simulated dataset.")
        st.stop()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="mixed"
    )

    df = df.sort_values("timestamp")

    models = sorted(df["model"].dropna().unique())

    selected_models = st.sidebar.multiselect(
        "Select Models",
        models,
        default=models
    )

    df = df[df["model"].isin(selected_models)]

    if df.empty:

        st.warning("Please select at least one model.")
        st.stop()

    st.sidebar.metric("Total Records", len(df))

    if st.sidebar.button("Refresh Data"):
        st.rerun()

    return df, data_source