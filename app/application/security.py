import base64
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any


HASH_ITERATIONS = 100_000
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-for-local-development")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))


class InvalidTokenError(Exception):
    pass


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        HASH_ITERATIONS,
    )
    encoded_hash = base64.urlsafe_b64encode(password_hash).decode("utf-8")
    return f"pbkdf2_sha256${HASH_ITERATIONS}${salt}${encoded_hash}"


def verify_password(password: str, stored_password_hash: str) -> bool:
    try:
        algorithm, iterations, salt, encoded_hash = stored_password_hash.split("$")
    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        int(iterations),
    )
    expected_hash = base64.urlsafe_b64decode(encoded_hash.encode("utf-8"))
    return hmac.compare_digest(password_hash, expected_hash)


def create_access_token(subject: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()),
    }
    return _encode_jwt(payload)


def decode_access_token(token: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise InvalidTokenError

    signing_input = f"{parts[0]}.{parts[1]}".encode("utf-8")
    expected_signature = _sign(signing_input)
    signature = _base64url_decode(parts[2])
    if not hmac.compare_digest(signature, expected_signature):
        raise InvalidTokenError

    payload = json.loads(_base64url_decode(parts[1]))
    expires_at = payload.get("exp")
    if not isinstance(expires_at, int):
        raise InvalidTokenError
    if datetime.now(timezone.utc).timestamp() > expires_at:
        raise InvalidTokenError

    return payload


def _encode_jwt(payload: dict[str, Any]) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    header_segment = _base64url_encode(json.dumps(header, separators=(",", ":")).encode())
    payload_segment = _base64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    signing_input = f"{header_segment}.{payload_segment}".encode("utf-8")
    signature_segment = _base64url_encode(_sign(signing_input))
    return f"{header_segment}.{payload_segment}.{signature_segment}"


def _sign(signing_input: bytes) -> bytes:
    return hmac.new(SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()


def _base64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("utf-8").rstrip("=")


def _base64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(f"{value}{padding}".encode("utf-8"))
