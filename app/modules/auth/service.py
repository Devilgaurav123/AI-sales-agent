"""
Business logic for registration, login, token refresh and logout.
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.constants import TokenType
from app.core.logger import logger
from app.core.security import hash_password, verify_password
from app.modules.auth.model import User
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schema import (
    RegisterResponse,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.modules.auth.security import create_access_token, create_refresh_token, decode_token, hash_token
from app.modules.auth.utils import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    mask_email,
)


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repository = AuthRepository(db)

    async def _issue_tokens(self, user: User) -> TokenResponse:
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.repository.store_refresh_token(user.id, hash_token(refresh_token), expires_at)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def register(self, payload: UserRegisterRequest) -> RegisterResponse:
        existing = await self.repository.get_user_by_email(payload.email)
        if existing is not None:
            raise EmailAlreadyRegisteredError()

        hashed = hash_password(payload.password)
        user = await self.repository.create_user(payload, hashed)
        tokens = await self._issue_tokens(user)
        await self.db.commit()

        logger.info(f"New user registered: {mask_email(user.email)} (company_id={user.company_id})")
        return RegisterResponse(user=UserResponse.model_validate(user), tokens=tokens)

    async def login(self, payload: UserLoginRequest) -> TokenResponse:
        user = await self.repository.get_user_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise InvalidCredentialsError()
        if not user.is_active:
            raise InvalidCredentialsError()

        tokens = await self._issue_tokens(user)
        await self.db.commit()

        logger.info(f"User logged in: {mask_email(user.email)}")
        return tokens

    async def refresh(self, refresh_token: str) -> TokenResponse:
        user_id = decode_token(refresh_token, TokenType.REFRESH)
        token_hash = hash_token(refresh_token)

        stored_token = await self.repository.get_valid_refresh_token(token_hash)
        if stored_token is None or stored_token.expires_at < datetime.now(timezone.utc):
            raise InvalidRefreshTokenError()

        user = await self.repository.get_user_by_id(user_id)
        if user is None or not user.is_active:
            raise InvalidRefreshTokenError()

        # Rotate: revoke the old refresh token, issue a brand new pair.
        await self.repository.revoke_refresh_token(token_hash)
        tokens = await self._issue_tokens(user)
        await self.db.commit()
        return tokens

    async def logout(self, refresh_token: str) -> None:
        token_hash = hash_token(refresh_token)
        await self.repository.revoke_refresh_token(token_hash)
        await self.db.commit()