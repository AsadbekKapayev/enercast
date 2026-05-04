import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, Query
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import Region, RegionsPublic, TrainingRequest, TrainingRequestPublic, TrainingRequestsPublic

from app.services.forecast_weather_service import fetch_weather_forecast
from app.services.prediction_service import predict_energy_consumption

router = APIRouter(prefix="/enercast", tags=["enercast"])

UPLOAD_DIR = Path("enercast_uploaded_files")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/data-upload", response_model=TrainingRequestPublic)
def create_training_request(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    name: str = Form(...),
    description: str | None = Form(None),
    region_id: uuid.UUID = Form(...),
    file: UploadFile = File(...),
) -> Any:
    # 1. Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="File name is empty")

    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    # 2. Validate region
    region = session.get(Region, region_id)

    if region is None:
        raise HTTPException(status_code=404, detail="Region not found")

    # 3. Save uploaded file
    safe_file_name = f"{uuid.uuid4()}_{file.filename}"
    file_path = UPLOAD_DIR / safe_file_name

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    # 4. Create TrainingRequest
    training_request = TrainingRequest(
        name=name,
        description=description,
        original_file_name=file.filename,
        file_path=str(file_path),
        status="Pending",
        owner_id=current_user.id,
        region_id=region.id,
    )

    session.add(training_request)
    session.commit()
    session.refresh(training_request)

    return training_request

@router.get("/training-requests", response_model=TrainingRequestsPublic)
def read_training_requests(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    if current_user.is_superuser:
        count_statement = select(func.count()).select_from(TrainingRequest)
        statement = select(TrainingRequest).offset(skip).limit(limit)
    else:
        count_statement = (
            select(func.count())
            .select_from(TrainingRequest)
            .where(TrainingRequest.owner_id == current_user.id)
        )
        statement = (
            select(TrainingRequest)
            .where(TrainingRequest.owner_id == current_user.id)
            .offset(skip)
            .limit(limit)
        )

    count = session.exec(count_statement).one()
    requests = session.exec(statement).all()

    return TrainingRequestsPublic(data=requests, count=count)

@router.get("/regions", response_model=RegionsPublic)
def get_regions(
    session: SessionDep,
) -> RegionsPublic:
    count_statement = select(func.count()).select_from(Region)
    count = session.exec(count_statement).one()

    statement = select(Region).order_by(Region.name)
    regions = session.exec(statement).all()

    return RegionsPublic(data=regions, count=count)

@router.get("/forecast")
def get_forecast(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    training_request_id: uuid.UUID,
    days: int = Query(default=1, ge=1, le=16),
) -> Any:
    training_request = session.get(TrainingRequest, training_request_id)

    if training_request is None:
        raise HTTPException(status_code=404, detail="Training request not found")

    if training_request.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    if training_request.status != "Ready":
        raise HTTPException(
            status_code=400,
            detail=f"Model is not ready. Current status: {training_request.status}",
        )

    if not training_request.model_path:
        raise HTTPException(status_code=400, detail="Model path is empty")

    region = session.get(Region, training_request.region_id)

    if region is None:
        raise HTTPException(status_code=404, detail="Region not found")

    weather_df = fetch_weather_forecast(
        latitude=region.latitude,
        longitude=region.longitude,
        forecast_days=days,
        timezone=region.timezone,
    )

    predictions = predict_energy_consumption(
        weather_df=weather_df,
        model_path=training_request.model_path,
    )

    return {
        "training_request_id": str(training_request.id),
        "region": region.name,
        "days": days,
        "data": predictions,
    }