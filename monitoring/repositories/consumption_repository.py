from sqlalchemy.orm import Session
from entities.hourly_consumption import HourlyConsumption
import datetime

def create_or_update_consumption(db: Session, device_id: str, timestamp: datetime, measurement: float) -> HourlyConsumption:
    hourly_timestamp = timestamp.replace(minute=0, second=0, microsecond=0)
    
    existing_entry = db.query(HourlyConsumption).filter_by(device_id=device_id, timestamp=hourly_timestamp).first()
    
    if existing_entry:
        existing_entry.hourly_value += measurement
        db.commit()
        db.refresh(existing_entry)
        return existing_entry
    else:
        new_consumption = HourlyConsumption(
            device_id=device_id,
            timestamp=hourly_timestamp,
            hourly_value=measurement
        )
        db.add(new_consumption)
        db.commit()
        db.refresh(new_consumption)
        return new_consumption

def get_consumption_by_device_and_day(db: Session, device_id: str, day: datetime.date) -> list[HourlyConsumption]:
    start_of_day = datetime.datetime.combine(day, datetime.time.min)
    end_of_day = datetime.datetime.combine(day, datetime.time.max)
    
    return db.query(HourlyConsumption).filter(
        HourlyConsumption.device_id == device_id,
        HourlyConsumption.timestamp >= start_of_day,
        HourlyConsumption.timestamp <= end_of_day
    ).order_by(HourlyConsumption.timestamp).all()

def delete_consumption_by_device_id(db: Session, device_id: str) -> int:
    deleted_count = db.query(HourlyConsumption).filter_by(device_id=device_id).delete(synchronize_session=False)
    db.commit()
    return deleted_count
