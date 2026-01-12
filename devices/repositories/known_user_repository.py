from sqlalchemy.orm import Session
from uuid import UUID
from entities.known_user import KnownUser

def create_known_user(db: Session, user_id: UUID) -> KnownUser:
    db_known_user = KnownUser(id=user_id)
    db.add(db_known_user)
    db.commit()
    db.refresh(db_known_user)
    return db_known_user

def get_known_user_by_id(db: Session, user_id: UUID) -> KnownUser | None:
    return db.query(KnownUser).filter(KnownUser.id == user_id).first()

def delete_by_id(db: Session, user_id: UUID) -> bool:
    db_known_user = db.query(KnownUser).filter(KnownUser.id == user_id).first()
    if db_known_user:
        db.delete(db_known_user)
        db.commit()
        return True
    return False
