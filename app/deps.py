"""Dependency injection: expone el RobotService singleton a los routers."""
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.services.robot_service import RobotService
from app.config import settings

_robot_service: RobotService | None = None

_bearer = HTTPBearer()


def init_robot_service(use_mock: bool) -> None:
    global _robot_service
    _robot_service = RobotService(use_mock=use_mock)


def get_robot_service() -> RobotService:
    return _robot_service


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(_bearer)) -> str:
    try:
        payload = jwt.decode(credentials.credentials, settings.jwt_secret_key, algorithms=["HS256"])
        username: str | None = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
