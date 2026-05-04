from sqlmodel import Session, select
import pandas as pd
from pathlib import Path

from app.core.db import engine
from app.models import TrainingRequest, Region
from app.services.weather_service import fetch_weather
from app.services.model_training import train_model


MODEL_DIR = Path("models")


def run_training_cycle():
    with Session(engine) as session:

        requests = session.exec(
            select(TrainingRequest)
            .where(TrainingRequest.status == "Pending")
        ).all()

        for req in requests:
            try:
                req.status = "Training"
                session.add(req)
                session.commit()

                region = session.get(Region, req.region_id)

                energy_df = pd.read_csv(req.file_path)
                energy_df["hour"] = pd.to_datetime(energy_df["hour"])

                start = energy_df["hour"].min().date().isoformat()
                end = energy_df["hour"].max().date().isoformat()

                weather_df = fetch_weather(
                    region.latitude,
                    region.longitude,
                    start,
                    end,
                    region.timezone
                )

                model_path = MODEL_DIR / f"{req.id}.pkl"

                path, rmse, r2 = train_model(
                    energy_df,
                    weather_df,
                    str(model_path)
                )

                req.status = "Ready"
                req.model_path = str(path)
                req.rmse = rmse
                req.r2_score = r2

            except Exception as e:
                req.status = "Failed"
                req.error_message = str(e)

            session.add(req)
            session.commit()