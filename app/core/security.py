"""
Generic cryptographic helpers (password hashing) used across the whole app.
JWT-specific logic lives in app/modules/auth/security.py.

NOTE: We use the `bcrypt` library directly instead of `passlib`. passlib
(last released in 2020) has a known incompatibility with modern bcrypt
versions (4.1+): its internal self-check raises
`ValueError: password cannot be longer than 72 bytes` even when the actual
password is short, because a legacy "wraparound bug" test it runs on
startup no longer behaves the same way against newer bcrypt releases.
Calling bcrypt directly avoids this entirely and is the approach the
bcrypt maintainers themselves recommend today.
"""
import bcrypt

from app.config.settings import settings

_MAX_BCRYPT_BYTES = 72


def hash_password(plain_password: str) -> str:
    password_bytes = _prepare_password(plain_password)
    salt = bcrypt.gensalt(rounds=settings.BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        password_bytes = _prepare_password(plain_password)
    except ValueError:
        return False
    try:
        return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))
    except ValueError:
        return False


def _prepare_password(plain_password: str) -> bytes:
    """
    bcrypt only ever uses the first 72 bytes of a password and silently
    ignores the rest. Instead of doing that silently (which can quietly
    weaken a user's password without them knowing), we explicitly reject
    anything over the limit.
    """
    password_bytes = plain_password.encode("utf-8")
    if len(password_bytes) > _MAX_BCRYPT_BYTES:
        raise ValueError(f"Password must be at most {_MAX_BCRYPT_BYTES} bytes long")
    return password_bytes