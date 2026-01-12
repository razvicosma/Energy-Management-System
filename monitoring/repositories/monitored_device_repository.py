from sqlalchemy.orm import Session
from entities.monitored_device import MonitoredDevice
from uuid import UUID

def create_or_update_device(db: Session, device_id: UUID, max_consumption: float, owner_id: UUID) -> MonitoredDevice:
    db_device = db.query(MonitoredDevice).filter(MonitoredDevice.id == device_id).first()
    if db_device:
        db_device.max_consumption = max_consumption
        db_device.owner_id = owner_id
    else:
        db_device = MonitoredDevice(id=device_id, max_consumption=max_consumption, owner_id=owner_id)
        db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def get_monitored_device(db: Session, device_id: UUID) -> MonitoredDevice | None:
    return db.query(MonitoredDevice).filter(MonitoredDevice.id == device_id).first()

def delete_monitored_device(db: Session, device_id: UUID) -> bool:
    db_device = db.query(MonitoredDevice).filter(MonitoredDevice.id == device_id).first()
    if db_device:
        db.delete(db_device)
        db.commit()
        return True
    return False
