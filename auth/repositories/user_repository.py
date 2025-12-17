from sqlalchemy.orm import Session
from entities.user import User

class UserRepository:

    @staticmethod
    def get_by_username(db: Session, username: str):
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def save(db: Session, user: User):
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete_by_username(db: Session, username: str) -> bool:
        user = db.query(User).filter(User.username == username).first()
        if user:
            db.delete(user)
            db.commit()
            return True
        return False

    @staticmethod
    def update_username(db: Session, old_username: str, new_username: str) -> User | None:
        user = db.query(User).filter(User.username == old_username).first()
        if user:
            user.username = new_username
            db.commit()
            db.refresh(user)
            return user
        return None