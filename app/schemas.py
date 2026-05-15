from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field


# ─── Auth ────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    identifier: str = Field(description="Username or email")
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class RegisterResponse(BaseModel):
    username: str
    email: str


# ─── Requests ────────────────────────────────────────────────────────────────

class ConnectRequest(BaseModel):
    robot_type: Literal["go2", "g1"]
    network_interface: Optional[str] = Field(default=None, examples=["eth0", "wlan0"])


class MoveRequest(BaseModel):
    vx: float = Field(ge=-1.0, le=1.0, description="Velocidad hacia adelante (m/s)")
    vy: float = Field(ge=-1.0, le=1.0, description="Velocidad lateral (m/s)")
    vyaw: float = Field(ge=-3.14159, le=3.14159, description="Velocidad angular (rad/s)")


class SpeedRequest(BaseModel):
    level: int = Field(ge=1, le=3, description="Nivel de velocidad: 1 (lento), 2 (medio), 3 (rápido)")


class ToggleRequest(BaseModel):
    enable: bool = Field(description="True para activar, False para desactivar")


# ─── Responses ───────────────────────────────────────────────────────────────

class ConnectResponse(BaseModel):
    success: bool
    robot_type: str
    connected_at: str


class DisconnectResponse(BaseModel):
    success: bool


class StatusResponse(BaseModel):
    connection_state: str
    robot_type: Optional[str] = None
    network_interface: Optional[str] = None
    connected_at: Optional[str] = None
    last_error: Optional[str] = None


class OkResponse(BaseModel):
    success: bool = True


class ActionsResponse(BaseModel):
    robot_type: str
    actions: list[str]


class ActionResponse(BaseModel):
    success: bool
    action: str


# ─── Errors ──────────────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    sdk_code: Optional[int] = None
    available: Optional[list[str]] = None
