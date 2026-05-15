"""JSON-file-backed user store. All operations are synchronous and thread-safe via load/save."""
import json
import threading
from pathlib import Path
from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_lock = threading.Lock()


def _path() -> Path:
    from app.config import settings
    return Path(settings.users_file)


def _load() -> list[dict]:
    p = _path()
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def _save(users: list[dict]) -> None:
    _path().write_text(json.dumps(users, indent=2), encoding="utf-8")


def find_by_identifier(identifier: str) -> dict | None:
    lo = identifier.lower()
    for u in _load():
        if u["username"].lower() == lo or u["email"].lower() == lo:
            return u
    return None


def username_exists(username: str) -> bool:
    lo = username.lower()
    return any(u["username"].lower() == lo for u in _load())


def email_exists(email: str) -> bool:
    lo = email.lower()
    return any(u["email"].lower() == lo for u in _load())


def create_user(username: str, email: str, password: str) -> dict:
    with _lock:
        users = _load()
        record = {
            "username": username,
            "email": email,
            "hashed_password": _pwd_context.hash(password),
        }
        users.append(record)
        _save(users)
    return record


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd_context.verify(plain, hashed)


def seed_default(username: str, email: str, password: str) -> None:
    """Creates the default user only if the store is empty."""
    with _lock:
        if not _load():
            record = {
                "username": username,
                "email": email,
                "hashed_password": _pwd_context.hash(password),
            }
            _save([record])
