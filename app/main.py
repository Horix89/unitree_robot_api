import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import settings
from fastapi import Depends
from app.deps import init_robot_service, get_current_user
from app import user_store
from app.errors import (
    RobotNotConnectedError,
    RobotAlreadyConnectedError,
    ActionNotSupportedError,
    SDKError,
)
from app.routers import connection, motion, actions, status, auth

logger = logging.getLogger(__name__)


def _configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(settings.log_level.upper())


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Se llama acá para correr DESPUÉS de que uvicorn configure su propio logging
    _configure_logging()
    logger.info("Startup: use_mock=%s", settings.use_mock)
    init_robot_service(use_mock=settings.use_mock)
    user_store.seed_default(settings.auth_username, settings.auth_email, settings.auth_password)
    yield
    logger.info("Shutdown")


app = FastAPI(
    title="Unitree Robot API",
    version="1.0.0",
    description="API REST para controlar robots Unitree Go2 y G1 desde aplicaciones móviles.",
    lifespan=lifespan,
)

# ─── Routers ─────────────────────────────────────────────────────────────────

@app.get("/ping", tags=["Health"])
def ping():
    return {"pong": True}


app.include_router(auth.router)
app.include_router(connection.router, tags=["Conexión"], dependencies=[Depends(get_current_user)])
app.include_router(status.router, tags=["Estado"], dependencies=[Depends(get_current_user)])
app.include_router(motion.router, tags=["Movimiento"], dependencies=[Depends(get_current_user)])
app.include_router(actions.router, tags=["Acciones"], dependencies=[Depends(get_current_user)])

# ─── Exception handlers ──────────────────────────────────────────────────────

@app.exception_handler(RobotNotConnectedError)
async def not_connected(req: Request, exc: RobotNotConnectedError):
    logger.warning("NOT_CONNECTED — %s %s", req.method, req.url.path)
    return JSONResponse(status_code=409, content={"error": "NOT_CONNECTED"})


@app.exception_handler(RobotAlreadyConnectedError)
async def already_connected(req: Request, exc: RobotAlreadyConnectedError):
    logger.warning("ALREADY_CONNECTED — %s %s", req.method, req.url.path)
    return JSONResponse(status_code=409, content={"error": "ALREADY_CONNECTED"})


@app.exception_handler(ActionNotSupportedError)
async def action_not_supported(req: Request, exc: ActionNotSupportedError):
    logger.warning("ACTION_NOT_FOUND: %s — available: %s", exc.action, exc.available)
    return JSONResponse(
        status_code=404,
        content={
            "error": "ACTION_NOT_FOUND",
            "action": exc.action,
            "available": exc.available,
        },
    )


@app.exception_handler(SDKError)
async def sdk_error(req: Request, exc: SDKError):
    logger.error("SDK_ERROR code=%s — %s %s", exc.sdk_code, req.method, req.url.path)
    return JSONResponse(
        status_code=503,
        content={"error": "SDK_ERROR", "sdk_code": exc.sdk_code},
    )
