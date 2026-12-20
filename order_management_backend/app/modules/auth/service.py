from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import UserLoginRequest, UserRegisterRequest
from fastapi import HTTPException, status

from app.utils.password import PasswordManagerUtil
from app.utils.tokens import TokenManagerUtil


class AuthService:

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def register_user(self, user_register_request: UserRegisterRequest) -> User:
        existing_user = self.user_repository.get_by_email(user_register_request.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        created_user = self.user_repository.create_user(
            User(
                email=user_register_request.email,
                full_name=user_register_request.full_name,
                hashed_password=PasswordManagerUtil.hash_password(
                    user_register_request.password
                ),
                role=UserRole.CUSTOMER,
            )
        )

        return created_user

    def authenticate_user(self, user_login_request: UserLoginRequest) -> str:
        user = self.user_repository.get_by_email(user_login_request.email)
        if not user or not PasswordManagerUtil.verify_password(
            user_login_request.password, user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive user"
            )

        return TokenManagerUtil.create_user_token(user.id)
