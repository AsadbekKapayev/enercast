import pandas as pd
import numpy as np
import joblib
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import root_mean_squared_error, r2_score


def train_model(energy_df, weather_df, model_path):

    energy_df["hour"] = pd.to_datetime(energy_df["hour"])
    weather_df["time"] = pd.to_datetime(weather_df["time"])

    df = energy_df.merge(
        weather_df,
        left_on="hour",
        right_on="time",
        how="inner"
    )

    if df.empty:
        raise ValueError("Merge failed: empty dataset")

    df["hour_of_day"] = df["hour"].dt.hour
    df["day_of_week"] = df["hour"].dt.dayofweek
    df["month"] = df["hour"].dt.month
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    df["time_index"] = (
        df["hour"] - df["hour"].min()
    ) / np.timedelta64(1, "h")

    if "holiday_ind" not in df.columns:
        df["holiday_ind"] = 0

    df = df.dropna()

    features = [
        "windBearing","temperature","dewPoint",
        "pressure","apparentTemperature","windSpeed","humidity",
        "holiday_ind","hour_of_day","day_of_week","month",
        "is_weekend","time_index"
    ]

    X = df[features]
    y = df["energy_sum"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, shuffle=False
    )

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    rmse = root_mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    Path(model_path).parent.mkdir(exist_ok=True)
    joblib.dump(model, model_path)

    return model_path, rmse, r2