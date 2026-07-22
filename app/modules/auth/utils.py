"""
Auth-module custom exceptions + small helpers.
(No separate exceptions.py exists for this module in the given tree.)
"""
from fastapi import HTTPException, status


class EmailAlreadyRegisteredError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")


class InvalidCredentialsError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")


class InvalidRefreshTokenError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")


def mask_email(email: str) -> str:
    """Used only for logging — never log a raw email next to a password."""
    local, _, domain = email.partition("@")
    if len(local) <= 2:
        return f"{local[0]}***@{domain}"
    return f"{local[0]}{'*' * (len(local) - 2)}{local[-1]}@{domain}"