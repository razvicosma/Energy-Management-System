from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.orm import Session
from uuid import UUID
from schemas.device_dto import DeviceDetailsDTO, DeviceDTO
from services import device_service
from data.database import get_db


router = APIRouter(
    prefix="/devices",
    tags=["devices"])

@router.get("", response_model=list[DeviceDTO], summary="Get all devices")
def get_devices(db: Session = Depends(get_db)):
    """
    Retrieve a list of all devices.
    """
    return device_service.list_devices(db)

@router.post("", status_code=status.HTTP_201_CREATED, summary="Create a new device")
def create_device(device: DeviceDetailsDTO, db: Session = Depends(get_db)):
    """
    Create a new device with the provided details.
    """
    new_id = device_service.create_device(db, device)
    return {"id": new_id, "message": "Device created successfully"}

@router.get("/{device_id}", response_model=DeviceDTO, summary="Get a device by ID")
def get_device(device_id: UUID = Path(..., description="The ID of the device to retrieve"), db: Session = Depends(get_db)):
    """
    Retrieve the details of a specific device by its ID.
    """
    device = device_service.get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device

@router.put("/{device_id}", response_model=DeviceDTO, summary="Update a device")
def update_device(device: DeviceDetailsDTO, device_id: UUID = Path(..., description="The ID of the device to update"), db: Session = Depends(get_db)):
    """
    Update the details of a specific device.
    """
    updated_device = device_service.update_device(db, device_id, device)
    if not updated_device:
        raise HTTPException(status_code=404, detail="Device not found")
    return updated_device

@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a device")
def delete_device(device_id: UUID = Path(..., description="The ID of the device to delete"), db: Session = Depends(get_db)):
    """
    Delete a specific device by its ID.
    """
    if not device_service.delete_device(db, device_id):
        raise HTTPException(status_code=404, detail="Device not found")
    return {"message": "Device deleted successfully"}

@router.delete("/by-owner/{owner_id}", status_code=status.HTTP_200_OK, summary="Delete devices by owner")
def delete_devices_by_owner(owner_id: UUID = Path(..., description="The ID of the owner whose devices to delete"), db: Session = Depends(get_db)):
    """
    Delete all devices associated with a specific owner.
    """
    deleted_count = device_service.delete_devices_by_owner(db, owner_id)
    return {"message": f"{deleted_count} devices deleted successfully"}

@router.get("/owner/{owner_id}", response_model=list[DeviceDTO], summary="Get devices by owner")
def get_devices_by_owner(owner_id: UUID = Path(..., description="The ID of the owner to retrieve devices for"), db: Session = Depends(get_db)):
    """
    Retrieve a list of all devices associated with a specific owner.
    """
    devices = device_service.get_devices_by_owner(db, owner_id)
    return devices