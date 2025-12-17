from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from schemas.auth_dto import RegisterDTO, LoginDTO, TokenDTO, UpdateRoleDTO
from services.auth_service import AuthService
from data.database import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", summary="Register a new user")
def register(dto: RegisterDTO, db: Session = Depends(get_db)):
    """
    Register a new user with a username and password.
    """
    try:
        return AuthService.register(db, dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=TokenDTO, summary="Log in a user")
def login(dto: LoginDTO, db: Session = Depends(get_db)):
    """
    Authenticate a user and return a JWT token.
    """
    try:
        return AuthService.login(db, dto)
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.get("/{username}", response_model=str, summary="Get user role")
def get_user_role(username: str = Path(..., description="The username of the user to retrieve the role for"), db: Session = Depends(get_db)):
    """
    Retrieve the role of a specific user.
    """
    try:
        return AuthService.get_user_role(db, username)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.put("/{username}", summary="Update user role")
def update_user_role(dto: UpdateRoleDTO, username: str = Path(..., description="The username of the user to update"), db: Session = Depends(get_db)):
    """
    Update the role of a specific user.
    """
    try:
        return AuthService.update_user_role(db, username, dto.role)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{username}", summary="Delete a user")
def delete_user(username: str = Path(..., description="The username of the user to delete"), db: Session = Depends(get_db)):
    """
    Delete a specific user.
    """
    try:
        AuthService.delete_user(db, username)
        return {"message": "User deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
