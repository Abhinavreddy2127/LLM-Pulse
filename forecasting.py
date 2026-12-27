
import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


def forecast_cost(df, days=7):

    data = df.copy()

    data["timestamp"] = pd.to_datetime(
        data["timestamp"]
    )

    # Calculate hourly API expenses
    hourly = (
        data.set_index("timestamp")["cost"]
        .resample("h")
        .sum()
        .reset_index()
    )

    # Remove potentially incomplete boundary hours
    hourly = hourly.iloc[1:-1].reset_index(drop=True)

    if len(hourly) < 10:
        raise ValueError(
            "Insufficient historical data for forecasting."
        )

    # Convert time into numerical values
    hourly["time_index"] = np.arange(len(hourly))

    X = hourly[["time_index"]]
    y = hourly["cost"]

    # Chronological 80:20 train-test split
    split = int(len(hourly) * 0.8)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    # Create and train the model
    model = LinearRegression()

    model.fit(X_train, y_train)

    # Test predictions
    predictions = np.maximum(
        model.predict(X_test), 0
    )

    # Model evaluation
    mae = mean_absolute_error(
        y_test, predictions
    )

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(y_test, predictions)

    # Retrain using all historical data
    model.fit(X, y)

    future_hours = days * 24

    future_index = pd.DataFrame({
        "time_index": np.arange(
            len(hourly),
            len(hourly) + future_hours
        )
    })

    # Predict future costs
    future_cost = np.maximum(
        model.predict(future_index), 0
    )

    future_dates = pd.date_range(
        start=hourly["timestamp"].max()
        + pd.Timedelta(hours=1),
        periods=future_hours,
        freq="h"
    )

    forecast = pd.DataFrame({
        "timestamp": future_dates,
        "cost": future_cost
    })

    metrics = {
        "mae": mae,
        "rmse": rmse,
        "r2": r2,
        "total_predicted_cost": future_cost.sum(),
        "average_daily_cost": future_cost.sum() / days
    }

    return hourly, forecast, metrics
