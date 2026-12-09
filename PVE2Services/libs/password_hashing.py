"""Password hashing with support for inputs longer than bcrypt's 72-byte limit.

bcrypt only considers the first 72 bytes of a password; version 5 raises a
``ValueError`` instead of silently truncating. Long passwords are therefore
pre-hashed with SHA-256 (base64 encoded, 44 bytes) so the whole password
contributes. Hashes created before this change used bcrypt's truncation, so
verification still falls back to the truncated input.
"""

import base64
import hashlib

import bcrypt

BCRYPT_MAX_BYTES = 72


def _bcrypt_input(password: str) -> bytes:
    raw = password.encode("utf-8")
    if len(raw) <= BCRYPT_MAX_BYTES:
        return raw
    return base64.b64encode(hashlib.sha256(raw).digest())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_bcrypt_input(password), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    raw = password.encode("utf-8")
    candidates = [_bcrypt_input(password)]
    if len(raw) > BCRYPT_MAX_BYTES:
        candidates.append(raw[:BCRYPT_MAX_BYTES])
    for candidate in candidates:
        try:
            if bcrypt.checkpw(candidate, hashed.encode()):
                return True
        except (ValueError, AttributeError):
            return False
    return False
