import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from data_loader import load_data
from forecasting import forecast_cost

st.title("Predictive Cost Analytics")

st.caption(
    "Machine learning-based forecasting of future API expenditure"
)

df, data_source = load_data()

# FORECAST CONFIGURATION

st.subheader("Forecast Configuration")

c1, c2 = st.columns(2)

with c1:

    forecast_days = st.selectbox(
        "Forecast Period",
        [1, 3, 7, 14, 30],
        index=2,
        format_func=lambda x: f"{x} Days"
    )

with c2:

    st.metric(
        "Prediction Model",
        "Linear Regression"
    )

st.info(
    "Predictions are based on historical estimated costs "
    "and may differ from actual future API charges."
)

# TRAIN FORECASTING MODEL

try:

    with st.spinner("Generating cost predictions..."):

        hourly, forecast, metrics = forecast_cost(
            df,
            days=forecast_days
        )

except ValueError as error:

    st.warning(str(error))

    st.info(
        "Try Simulated Data if your live dataset "
        "does not contain enough hourly observations."
    )

    st.stop()

# COST METRICS

st.divider()

st.subheader("Cost Prediction Summary")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Historical Cost",
    f"${df['cost'].sum():.4f}"
)

m2.metric(
    "Predicted Total Cost",
    f"${metrics['total_predicted_cost']:.4f}"
)

m3.metric(
    "Predicted Daily Cost",
    f"${metrics['average_daily_cost']:.4f}"
)

m4.metric(
    "Forecast Period",
    f"{forecast_days} Days"
)

# PREPARE FORECAST DATA

hourly = hourly.copy()
forecast = forecast.copy()

# Identify the cost columns

historical_cost_col = next(
    col for col in hourly.columns
    if "cost" in col.lower()
)

predicted_cost_col = next(
    col for col in forecast.columns
    if "cost" in col.lower()
)

# HISTORICAL VS PREDICTED COST

st.divider()

st.subheader("Historical vs Predicted Cost")

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=hourly["timestamp"],
        y=hourly[historical_cost_col],
        mode="lines",
        name="Historical Cost",
        line=dict(
            color="#818CF8",
            width=2
        )
    )
)

fig.add_trace(
    go.Scatter(
        x=forecast["timestamp"],
        y=forecast[predicted_cost_col],
        mode="lines",
        name="Predicted Cost",
        line=dict(
            color="#10B981",
            width=3,
            dash="dash"
        )
    )
)

fig.update_layout(
    title="API Cost Forecast",
    xaxis_title="Date and Time",
    yaxis_title="Estimated Cost ($)",
    hovermode="x unified"
)

st.plotly_chart(
    fig,
    width="stretch"
)

# DAILY COST FORECAST

st.subheader("Daily Cost Predictions")

daily_forecast = forecast.copy()

daily_forecast["date"] = pd.to_datetime(
    daily_forecast["timestamp"]
).dt.date

daily_forecast = daily_forecast.groupby(
    "date"
)[predicted_cost_col].sum().reset_index()

fig = px.bar(
    daily_forecast,
    x="date",
    y=predicted_cost_col,
    title="Predicted Cost by Calendar Date",
    color_discrete_sequence=["#10B981"]
)

st.plotly_chart(
    fig,
    width="stretch"
)

# MODEL EVALUATION

st.divider()

st.subheader("Machine Learning Model Evaluation")

e1, e2, e3 = st.columns(3)

e1.metric(
    "MAE",
    f"{metrics['mae']:.6f}"
)

e2.metric(
    "RMSE",
    f"{metrics['rmse']:.6f}"
)

e3.metric(
    "R² Score",
    f"{metrics['r2']:.4f}"
)

if metrics["r2"] < 0:

    st.warning(
        "The model performs worse than the mean baseline "
        "on the evaluation dataset. "
        "Treat these predictions with caution."
    )

elif metrics["r2"] >= 0.7:

    st.success(
        "The model shows a relatively strong fit "
        "on the evaluation dataset."
    )

else:

    st.info(
        "The model has limited predictive performance. "
        "More representative historical data may help."
    )

# FORECAST TABLE

st.divider()

st.subheader("Detailed Forecast Records")

st.dataframe(
    forecast,
    width="stretch",
    hide_index=True
)

# EXPORT REPORTS

st.download_button(
    "Download Hourly Forecast",
    forecast.to_csv(index=False),
    file_name="hourly_cost_forecast.csv",
    mime="text/csv"
)

st.download_button(
    "Download Daily Forecast",
    daily_forecast.to_csv(index=False),
    file_name="daily_cost_forecast.csv",
    mime="text/csv"
)

st.caption(
    "Forecasts are estimates, not guaranteed future costs. "
    "Calendar dates at the beginning and end of the "
    "forecast may contain partial days."
)