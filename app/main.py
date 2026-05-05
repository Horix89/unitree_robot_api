from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.deps import init_robot_service
from app.errors import (
    RobotNotConnectedError,
    RobotAlreadyConnectedError,
    ActionNotSupportedError,
    SDKError,
)
from app.routers import connection, motion, actions, status


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_robot_service(use_mock=settings.use_mock)
    yield


app = FastAPI(
    title="Unitree Robot API",
    version="1.0.0",
    description="API REST para controlar robots Unitree Go2 y G1 desde aplicaciones móviles.",
    lifespan=lifespan,
)

# ─── Routers ─────────────────────────────────────────────────────────────────

app.include_router(connection.router, tags=["Conexión"])
app.include_router(status.router, tags=["Estado"])
app.include_router(motion.router, tags=["Movimiento"])
app.include_router(actions.router, tags=["Acciones"])

# ─── Exception handlers ──────────────────────────────────────────────────────

@app.exception_handler(RobotNotConnectedError)
async def not_connected(_: Request, exc: RobotNotConnectedError):
    return JSONResponse(status_code=409, content={"error": "NOT_CONNECTED"})


@app.exception_handler(RobotAlreadyConnectedError)
async def already_connected(_: Request, exc: RobotAlreadyConnectedError):
    return JSONResponse(status_code=409, content={"error": "ALREADY_CONNECTED"})


@app.exception_handler(ActionNotSupportedError)
async def action_not_supported(_: Request, exc: ActionNotSupportedError):
    return JSONResponse(
        status_code=404,
        content={
            "error": "ACTION_NOT_FOUND",
            "action": exc.action,
            "available": exc.available,
        },
    )


@app.exception_handler(SDKError)
async def sdk_error(_: Request, exc: SDKError):
    return JSONResponse(
        status_code=503,
        content={"error": "SDK_ERROR", "sdk_code": exc.sdk_code},
    )
