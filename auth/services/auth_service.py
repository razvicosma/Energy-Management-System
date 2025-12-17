from sqlalchemy.orm import Session
from repositories.user_repository import UserRepository
from schemas.auth_dto import RegisterDTO, LoginDTO, TokenDTO
from entities.user import User
from jose import jwt
from datetime import datetime, timedelta
import os
import bcrypt
from uuid import UUID

SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"
ACCESS_EXPIRE_MIN = 60

class AuthService:

    @staticmethod
    def register(db: Session, dto: RegisterDTO):
        if UserRepository.get_by_username(db, dto.username):
            raise Exception("Username already exists")

        
        password_bytes = dto.password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt).decode('utf-8')

        user = User(username=dto.username, hashed_password=hashed, role=dto.role)
        return UserRepository.save(db, user)

    @staticmethod
    def login(db: Session, dto: LoginDTO) -> TokenDTO:
        user = UserRepository.get_by_username(db, dto.username)
        if not user:
            raise Exception("Invalid username or password")

        # Convert submitted password to bytes
        password_bytes = dto.password.encode('utf-8')

        # Convert stored hashed password from DB to bytes
        stored_hash = user.hashed_password.encode('utf-8')

        # Verify password
        if not bcrypt.checkpw(password_bytes, stored_hash):
            raise Exception("Invalid username or password")

        payload = {
            "user_id": str(user.id),
            "sub": user.username,
            "role": user.role,
            "exp": datetime.utcnow() + timedelta(minutes=ACCESS_EXPIRE_MIN)
        }

        token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
        return TokenDTO(access_token=token)

    @staticmethod
    def delete_user(db: Session, username: str) -> bool:
        if not UserRepository.delete_by_username(db, username):
            raise Exception("User not found")
        return True

    @staticmethod
    def get_user_role(db: Session, username: str) -> str:
        user = UserRepository.get_by_username(db, username)
        if not user:
            raise Exception("User not found")
        return user.role

    @staticmethod
    def update_user_role(db: Session, username: str, role: str) -> User:
        user = UserRepository.get_by_username(db, username)
        if not user:
            raise Exception("User not found")
        user.role = role
        return UserRepository.save(db, user)

    @staticmethod
    def create_user_from_event(db: Session, user_id: str, username: str, hashed_password: str, role: str):
        """
        Creates an authentication user record based on an event from the users microservice.
        """
        if UserRepository.get_by_username(db, username):
            print(f" User with username {username} already exists in auth service, skipping creation.")
            return

        user = User(id=UUID(user_id), username=username, hashed_password=hashed_password, role=role)
        UserRepository.save(db, user)
        print(f" Created auth user from event: {username} (ID: {user_id})")

    @staticmethod
    def update_username_from_event(db: Session, user_id: str, old_username: str, new_username: str):
        """
        Updates a user's username based on an event from the users microservice.
        """
        # Ideally we should find by ID now, but for now we'll stick to updating by username 
        # as the repository layer might not support update by ID yet without more changes.
        # But we accept the ID to being future proof and for logging.
        updated_user = UserRepository.update_username(db, old_username, new_username)
        if updated_user:
            print(f" Updated username from {old_username} to {new_username} (ID: {user_id})")
        else:
            print(f" User with username {old_username} not found, skipping update.")

    @staticmethod
    def delete_user_from_event(db: Session, user_id: str, username: str):
        """
        Deletes an authentication user record based on an event from the users microservice.
        """
        if UserRepository.delete_by_username(db, username):
            print(f" Deleted auth user from event: {username} (ID: {user_id})")
        else:
            print(f" User with username {username} not found in auth service, skipping deletion.")