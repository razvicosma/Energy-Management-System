from sqlalchemy.orm import Session
from uuid import UUID
from entities.device import Device
from schemas.device_dto import DeviceDetailsDTO

def create_device(db: Session, device: DeviceDetailsDTO) -> Device:
    db_device = Device(
        name=device.name, 
        max_consumption=device.max_consumption, 
        owner_id=device.owner_id
    )
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def get_device_by_id(db: Session, device_id: UUID) -> Device | None:
    return db.query(Device).filter(Device.id == device_id).first()

def list_all_devices(db: Session) -> list[Device]:
    return db.query(Device).all()

def update_device(db: Session, device_id: UUID, device_data: DeviceDetailsDTO) -> Device | None:
    db_device = db.query(Device).filter(Device.id == device_id).first()
    if db_device:
        db_device.name = device_data.name
        db_device.max_consumption = device_data.max_consumption
        db_device.owner_id = device_data.owner_id
        db.commit()
        db.refresh(db_device)
    return db_device

def delete_device(db: Session, device_id: UUID) -> bool:
    db_device = db.query(Device).filter(Device.id == device_id).first()
    if db_device:
        db.delete(db_device)
        db.commit()
        return True
    return False

def delete_by_owner_id(db: Session, owner_id: UUID) -> int:
    deleted_count = db.query(Device).filter(Device.owner_id == owner_id).delete()
    db.commit()
    return deleted_count

def list_devices_by_owner(db: Session, owner_id: UUID) -> list[Device]:
    return db.query(Device).filter(Device.owner_id == owner_id).all()