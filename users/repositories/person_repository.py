from sqlalchemy.orm import Session
from uuid import UUID
from entities.person import Person
from schemas.person_dto import PersonDetailsDTO

def create_person(db: Session, person: PersonDetailsDTO) -> Person:
    db_person = Person(name=person.name, email=person.email, age=person.age)
    db.add(db_person)
    db.commit()
    db.refresh(db_person)
    return db_person

def get_person_by_id(db: Session, person_id: UUID) -> Person | None:
    return db.query(Person).filter(Person.id == person_id).first()

def list_all_people(db: Session) -> list[Person]:
    return db.query(Person).all()

def get_person_by_name(db: Session, name: str) -> Person | None:
    return db.query(Person).filter(Person.name == name).first()

def update_person(db: Session, person: Person, updated_data: PersonDetailsDTO) -> Person:
    for field, value in updated_data.model_dump(exclude_unset=True).items():
        setattr(person, field, value)
    db.commit()
    db.refresh(person)
    return person

def delete_person(db: Session, person: Person) -> None:
    db.delete(person)
    db.commit()