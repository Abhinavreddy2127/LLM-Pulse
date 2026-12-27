import streamlit as st
import plotly.express as px

from data_loader import load_data


st.title("Performance Overview")

st.caption(
    "Monitor your LLM application performance"
)

df, data_source = load_data()

# Key performance indicators

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Total Requests",
    f"{len(df):,}"
)

c2.metric(
    "Average Latency",
    f"{df['latency'].mean():.2f} s"
)

c3.metric(
    "Total Tokens",
    f"{df['total_tokens'].sum():,}"
)

c4.metric(
    "Estimated Cost",
    f"${df['cost'].sum():.6f}"
)

c5.metric(
    "Success Rate",
    f"{(df['status'] == 'Success').mean()*100:.2f}%"
)

st.divider()

# Request activity

hourly = (
    df.set_index("timestamp")
    .resample("h")
    .size()
    .reset_index(name="requests")
)

fig = px.area(
    hourly,
    x="timestamp",
    y="requests",
    title="API Request Activity",
    color_discrete_sequence=["#818CF8"]
)

st.plotly_chart(
    fig,
    width="stretch"
)

# Model usage and request status

left, right = st.columns(2)

with left:

    fig = px.pie(
        df,
        names="model",
        title="Model Usage",
        hole=0.5
    )

    st.plotly_chart(fig, width="stretch")

with right:

    fig = px.pie(
        df,
        names="status",
        title="Request Status",
        hole=0.5,
        color="status",
        color_discrete_map={
            "Success": "#10B981",
            "Failed": "#EF4444"
        }
    )

    st.plotly_chart(fig, width="stretch")

# Recent requests

st.subheader("Recent API Requests")

st.dataframe(
    df.sort_values(
        "timestamp",
        ascending=False
    ).head(10),
    width="stretch",
    hide_index=True
)