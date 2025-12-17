from sqlalchemy.orm import Session
from uuid import UUID
from schemas.device_dto import DeviceDetailsDTO, DeviceDTO
from repositories import device_repository, known_user_repository
from rabbitmq.publisher import publish_device_deleted_event, publish_device_created_event, publish_device_updated_event # Import the publisher

def create_device(db: Session, device: DeviceDetailsDTO) -> UUID:
    db_device = device_repository.create_device(db, device)
    # Publish created event for monitoring sync
    publish_device_created_event(DeviceDTO.model_validate(db_device))
    return db_device.id

def get_device(db: Session, device_id: UUID) -> DeviceDTO | None:
    db_device = device_repository.get_device_by_id(db, device_id)
    if db_device is None:
        return None
    return DeviceDTO.model_validate(db_device)

def list_devices(db: Session) -> list[DeviceDTO]:
    db_devices = device_repository.list_all_devices(db)
    return [DeviceDTO.model_validate(d) for d in db_devices]

def update_device(db: Session, device_id: UUID, device: DeviceDetailsDTO) -> DeviceDTO | None:
    db_device = device_repository.update_device(db, device_id, device)
    if db_device is None:
        return None
    dto = DeviceDTO.model_validate(db_device)
    # Publish updated event for monitoring sync
    publish_device_updated_event(dto)
    return dto

def delete_device(db: Session, device_id: UUID) -> bool:
    is_deleted = device_repository.delete_device(db, device_id)
    if is_deleted:
        publish_device_deleted_event(device_id) # Publish event after successful deletion
    return is_deleted

def delete_devices_by_owner(db: Session, owner_id: UUID) -> int:
    devices_to_delete = device_repository.list_devices_by_owner(db, owner_id)
    deleted_count = 0
    for device in devices_to_delete:
        if delete_device(db, device.id):
            deleted_count += 1
    return deleted_count

def get_devices_by_owner(db: Session, owner_id: UUID) -> list[DeviceDTO]:
    db_devices = device_repository.list_devices_by_owner(db, owner_id)
    return [DeviceDTO.model_validate(d) for d in db_devices]

def delete_devices_by_owner_id_from_event(db: Session, owner_id: UUID):
    devices_to_delete = device_repository.list_devices_by_owner(db, owner_id)
    deleted_count = 0
    for device in devices_to_delete:
        if delete_device(db, device.id):
            deleted_count += 1
    print(f" Deleted {deleted_count} devices for owner ID: {owner_id}")

def delete_known_user_from_event(db: Session, user_id: UUID):
    if known_user_repository.delete_by_id(db, user_id):
        print(f" Deleted known user ID: {user_id}")
    else:
        print(f" Known user with ID {user_id} not found, skipping deletion.")