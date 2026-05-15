import logging
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, status
from jose import jwt
from app.schemas import LoginRequest, TokenResponse, RegisterRequest, RegisterResponse
from app.config import settings
from app import user_store

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Auth"])


def _issue_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    return jwt.encode({"sub": username, "exp": expire}, settings.jwt_secret_key, algorithm="HS256")


@router.post("/auth/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest):
    logger.info("POST /auth/register username=%s email=%s", body.username, body.email)
    if user_store.username_exists(body.username):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
    if user_store.email_exists(body.email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    user = user_store.create_user(body.username, body.email, body.password)
    logger.info("User registered: %s", body.username)
    return RegisterResponse(username=user["username"], email=user["email"])


@router.post("/auth/token", response_model=TokenResponse)
def login(body: LoginRequest):
    logger.info("POST /auth/token identifier=%s", body.identifier)
    user = user_store.find_by_identifier(body.identifier)
    if user is None or not user_store.verify_password(body.password, user["hashed_password"]):
        logger.warning("Failed login attempt for identifier=%s", body.identifier)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = _issue_token(user["username"])
    logger.info("Token issued for user=%s", user["username"])
    return TokenResponse(access_token=token)
