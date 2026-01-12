import bcrypt
from sqlalchemy.orm import Session
from uuid import UUID
from schemas.person_dto import PersonDetailsDTO, PersonDTO, PersonEditDTO
from repositories import person_repository
from rabbitmq.publisher import publish_user_created_event, publish_user_updated_event, publish_user_deleted_event

def create_person(db: Session, person: PersonDetailsDTO) -> UUID:
    # Hash the password
    password_bytes = person.password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt).decode('utf-8')

    # Create the person in the database (without hashed password, as per previous instruction)
    db_person = person_repository.create_person(
        db=db, 
        person=person
    )
    
    # Publish event after successful creation
    publish_user_created_event(
        user_id=db_person.id,
        username=person.name, # Assuming name is the username
        hashed_password=hashed_password,
        role=person.role
    )
    return db_person.id

def get_person(db: Session, person_id: UUID) -> PersonEditDTO | None:
    db_person = person_repository.get_person_by_id(db, person_id)
    if db_person is None:
        return None
    return PersonEditDTO.model_validate(db_person)

def list_people(db: Session) -> list[PersonDTO]:
    db_people = person_repository.list_all_people(db)
    return [PersonDTO.model_validate(p) for p in db_people]

def get_person_by_name(db: Session, name: str) -> PersonDTO | None:
    db_person = person_repository.get_person_by_name(db, name)
    if db_person is None:
        return None
    return PersonDTO.model_validate(db_person)

def update_person(db: Session, person_id: UUID, updated_data: PersonDetailsDTO) -> PersonDTO | None:
    person = person_repository.get_person_by_id(db, person_id)
    if person is None:
        return None
    updated_person = person_repository.update_person(db, person, updated_data)
    return PersonDTO.model_validate(updated_person)

def update_person_details(db: Session, person_id: UUID, updated_data: PersonEditDTO) -> PersonDTO | None:
    person = person_repository.get_person_by_id(db, person_id)
    if person is None:
        return None
    old_username = person.name
    updated_person = person_repository.update_person(db, person, updated_data)
    if old_username != updated_person.name:
        publish_user_updated_event(person.id, old_username, updated_person.name)
    return PersonDTO.model_validate(updated_person)

def delete_person(db: Session, person_id: UUID) -> bool:
    person = person_repository.get_person_by_id(db, person_id)
    if person is None:
        return False
    username = person.name
    user_id = person.id
    person_repository.delete_person(db, person)
    publish_user_deleted_event(user_id, username)
    return True