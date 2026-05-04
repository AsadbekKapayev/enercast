import requests
import pandas as pd


def fetch_weather(latitude, longitude, start_date, end_date, timezone="auto"):
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "temperature_2m,relative_humidity_2m,dew_point_2m,apparent_temperature,wind_speed_10m,wind_direction_10m,surface_pressure",
        "timezone": timezone,
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()["hourly"]

    df = pd.DataFrame(data)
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