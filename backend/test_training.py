import pandas as pd
from app.services.weather_service import fetch_weather
from app.services.model_training import train_model

# загрузка energy
energy_df = pd.read_csv("hourly_energy_for_enercast.csv")
energy_df["hour"] = pd.to_datetime(energy_df["hour"])

start = energy_df["hour"].min().date().isoformat()
end = energy_df["hour"].max().date().isoformat()

weather_df = fetch_weather(
    43.2567, 76.9286, start, end, "Asia/Almaty"
)

model_path, rmse, r2 = train_model(
    energy_df,
    weather_df,
    "test_model.pkl"
)