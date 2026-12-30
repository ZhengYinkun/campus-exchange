"""账号密码哈希与会话 token 工具，基于标准库实现，不引入额外依赖。"""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

ITERATIONS = 100_000
# 会话 token 有效期：过期后需重新登录。
TOKEN_TTL = timedelta(days=7)


def hash_password(password: str, salt: str) -> str:
    """用 PBKDF2-HMAC-SHA256 派生密码哈希，不存明文。"""
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), ITERATIONS
    )
    return digest.hex()


def verify_password(password: str, salt: str, expected: str) -> bool:
    candidate = hash_password(password, salt)
    return hmac.compare_digest(candidate, expected)


def new_salt() -> str:
    return secrets.token_hex(16)


def new_token() -> str:
    return secrets.token_hex(32)


def token_expiry() -> datetime:
    """当前 token 的过期时刻。"""
    return datetime.now(timezone.utc) + TOKEN_TTL
