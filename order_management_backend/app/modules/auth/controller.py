from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import (
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth & Users"])


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(
    payload: UserRegisterRequest, db: Session = Depends(get_db)
) -> UserResponse:
    auth_service = AuthService(UserRepository(db))
    return auth_service.register_user(payload)


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    auth_service = AuthService(UserRepository(db))
    token = auth_service.authenticate_user(payload)
    return TokenResponse(access_token=token)
