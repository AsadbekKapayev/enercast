import joblib
import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
    "windBearing",
    "temperature",
    "dewPoint",
    "pressure",
    "apparentTemperature",
    "windSpeed",
    "humidity",
    "holiday_ind",
    "hour_of_day",
    "day_of_week",
    "month",
    "is_weekend",
    "time_index",
]


def predict_energy_consumption(
    weather_df: pd.DataFrame,
    model_path: str,
) -> list[dict]:
    df = weather_df.copy()

    df["time"] = pd.to_datetime(df["time"]).dt.floor("h")

    df["hour_of_day"] = df["time"].dt.hour
    df["day_of_week"] = df["time"].dt.dayofweek
    df["month"] = df["time"].dt.month
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)
    df["holiday_ind"] = 0

    df["time_index"] = (
        df["time"] - df["time"].min()
    ) / np.timedelta64(1, "h")

    df = df.fillna(0)

    X = df[FEATURE_COLUMNS]

    model = joblib.load(model_path)
    predictions = model.predict(X)

    df["prediction"] = predictions

    return [
        {
            "time": row["time"].isoformat(),
            "predicted_energy": float(row["prediction"]),
        }
        for _, row in df.iterrows()
    ]