from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas.consumption_dto import HourlyConsumptionDTO
from services import monitoring_service
from data.database import get_db
import datetime

router = APIRouter(
    prefix="/monitoring",
    tags=["monitoring"]
)

@router.get("/consumption/{device_id}", response_model=list[HourlyConsumptionDTO], summary="Get hourly consumption for a device")
def get_consumption(device_id: str, date: datetime.date, db: Session = Depends(get_db)):
    """
    Retrieve hourly consumption for a specific device on a given day.
    """
    consumption_data = monitoring_service.get_consumption_for_device(db, device_id, date)
    if not consumption_data:
        raise HTTPException(status_code=404, detail="No consumption data found for this device and day")
    return consumption_data
