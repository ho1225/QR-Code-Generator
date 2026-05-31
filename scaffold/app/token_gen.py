import hashlib
import string
import time

from sqlalchemy.orm import Session

from .models import UrlMapping

BASE62_CHARS = string.ascii_letters + string.digits  # a-zA-Z0-9
TOKEN_LENGTH = 7
MAX_RETRIES = 10


def base62_encode(data: bytes) -> str:
    """Convert bytes to Base62 string."""
    num = int.from_bytes(data, "big")
    if num == 0:
        return BASE62_CHARS[0]
    result = []
    while num > 0:
        num, remainder = divmod(num, 62)
        result.append(BASE62_CHARS[remainder])
    return "".join(reversed(result))


def token_exists_in_db(db: Session, token: str) -> bool:
    return db.query(UrlMapping).filter(UrlMapping.token == token).first() is not None


def generate_token(url: str, db: Session) -> str:
    """SHA-256 + nonce + Base62 token generation with collision retry."""
    # TODO: Implement this function
    #
    # Design decision: hash-based tokens give us short, deterministic-ish IDs,
    # but we must handle collisions as the table grows.
    #
    # Hints:
    # 1. Loop up to MAX_RETRIES. Each attempt: hash (url + a varying nonce)
    #    with SHA-256, pass the digest to base62_encode(), truncate to TOKEN_LENGTH.
    # 2. Use token_exists_in_db() to check for collisions — return on the first
    #    free token, raise RuntimeError if all retries are exhausted.
    for attempt in range(MAX_RETRIES):
        # nonce: high-resolution timestamp plus attempt counter to reduce chance
        # of generating the same value across rapid successive calls
        nonce = f"{time.time_ns()}-{attempt}"

        hasher = hashlib.sha256()
        hasher.update(url.encode("utf-8"))
        hasher.update(nonce.encode("utf-8"))
        digest = hasher.digest()

        token = base62_encode(digest)[:TOKEN_LENGTH]

        # check collision in DB
        if not token_exists_in_db(db, token):
            return token

    # exhausted retries
    raise RuntimeError(f"failed to generate unique token after {MAX_RETRIES} attempts")
