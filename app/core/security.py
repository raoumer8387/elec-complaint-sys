from datetime import UTC, datetime, timedelta
import hashlib
import secrets
from typing import Any
from uuid import UUID, uuid4

import jwt
from passlib.context import CryptContext

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(password: str) -> str:
    return str(pwd_context.hash(password))


def verify_password(plain_password: str, password_hash: str) -> bool:
    return bool(pwd_context.verify(plain_password, password_hash))


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_secure_token(nbytes: int = 48) -> str:
    return secrets.token_urlsafe(nbytes)


def create_access_token(
    *,
    user_id: UUID,
    role: str,
    company_id: UUID | None = None,
    expires_delta: timedelta | None = None,
) -> tuple[str, int]:
    settings = get_settings()
    delta = expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    now = datetime.now(UTC)
    expire = now + delta
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "company_id": str(company_id) if company_id else None,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "jti": str(uuid4()),
    }
    encoded = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded, int(delta.total_seconds())


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthenticationError(
            code="TOKEN_EXPIRED",
            message="Access token has expired.",
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise AuthenticationError(
            code="INVALID_TOKEN",
            message="Invalid access token.",
        ) from exc

    if payload.get("type") != "access" or not payload.get("sub"):
        raise AuthenticationError(
            code="INVALID_TOKEN",
            message="Invalid access token payload.",
        )
    return payload
