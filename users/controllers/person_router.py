from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.orm import Session
from uuid import UUID
from schemas.person_dto import PersonDetailsDTO, PersonDTO, PersonEditDTO
from services import person_service
from data.database import get_db

router = APIRouter(
    prefix="/users",
    tags=["users"])

@router.get("", response_model=list[PersonDTO], summary="Get all people")
def get_people(db: Session = Depends(get_db)):
    """
    Retrieve a list of all people.
    """
    return person_service.list_people(db)

@router.post("", status_code=status.HTTP_201_CREATED, summary="Create a new person")
def create_person(person: PersonDetailsDTO, db: Session = Depends(get_db)):
    """
    Create a new person with the provided details.
    """
    new_id = person_service.create_person(db, person)
    return {"id": new_id, "message": "Person created successfully"}

@router.get("/{person_id}", response_model=PersonEditDTO, summary="Get a person by ID")
def get_person(person_id: UUID = Path(..., description="The ID of the person to retrieve"), db: Session = Depends(get_db)):
    """
    Retrieve the details of a specific person by their ID.
    """
    person = person_service.get_person(db, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person

@router.get("/by-name/{name}", response_model=PersonDTO, summary="Get a person by name")
def get_person_by_name(name: str = Path(..., description="The name of the person to retrieve"), db: Session = Depends(get_db)):
    """
    Retrieve the details of a specific person by their name.
    """
    person = person_service.get_person_by_name(db, name)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person

@router.put("/{person_id}", response_model=PersonDTO, summary="Update a person's details")
def update_person_details(person: PersonEditDTO, person_id: UUID = Path(..., description="The ID of the person to update"), db: Session = Depends(get_db)):
    """
    Update the details of a specific person.
    """
    updated_person = person_service.update_person_details(db, person_id, person)
    if not updated_person:
        raise HTTPException(status_code=404, detail="Person not found")
    return updated_person

@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a person")
def delete_person(person_id: UUID = Path(..., description="The ID of the person to delete"), db: Session = Depends(get_db)):
    """
    Delete a specific person by their ID.
    """
    if not person_service.delete_person(db, person_id):
        raise HTTPException(status_code=404, detail="Person not found")
    return {"message": "Person deleted successfully"}