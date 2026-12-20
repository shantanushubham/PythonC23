from datetime import datetime, timedelta, timezone
from app.core.config import settings
import jwt


class TokenManagerUtil:

    def create_access_token(jwt_data: dict) -> str:

        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

        payload = {**jwt_data, "exp": expire}
        return jwt.encode(
            payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )

    def create_user_token(user_id: int) -> str:
        return TokenManagerUtil.create_access_token({"user_id": user_id})

    def decode_access_token(token: str) -> dict:
        return jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
