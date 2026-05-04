import pandas as pd
import requests


def fetch_weather_forecast(
    latitude: float,
    longitude: float,
    forecast_days: int,
    timezone: str = "auto",
) -> pd.DataFrame:
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "forecast_days": forecast_days,
        "timezone": timezone,
        "hourly": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "dew_point_2m",
            "apparent_temperature",
            "wind_speed_10m",
            "wind_direction_10m",
            "surface_pressure",
        ]),
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    df = pd.DataFrame(response.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    return df.rename(columns={
        "temperature_2m": "temperature",
        "relative_humidity_2m": "humidity",
        "dew_point_2m": "dewPoint",
        "apparent_temperature": "apparentTemperature",
        "wind_speed_10m": "windSpeed",
        "wind_direction_10m": "windBearing",
        "surface_pressure": "pressure",
    })