import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, Depends
from app.schemas import MoveRequest, OkResponse
from app.deps import get_robot_service
from app.services.robot_service import RobotService
from app.errors import SDKError

router = APIRouter()
_executor = ThreadPoolExecutor(max_workers=2)


async def _run(fn, *args):
    """Corre una función bloqueante del SDK en un thread pool."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, fn, *args)


def _check(code: int) -> None:
    if code != 0:
        raise SDKError(code)


@router.post("/move", response_model=OkResponse)
async def move(body: MoveRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    # Go2.Move() es NoReply (no bloquea), G1.Move() es blocking — run_in_executor cubre ambos
    code = await _run(gateway.move, body.vx, body.vy, body.vyaw)
    _check(code)
    return OkResponse()


@router.post("/stop", response_model=OkResponse)
async def stop(svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.stop)
    _check(code)
    return OkResponse()


@router.post("/standup", response_model=OkResponse)
async def standup(svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.stand_up)
    _check(code)
    return OkResponse()


@router.post("/sitdown", response_model=OkResponse)
async def sitdown(svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.sit_down)
    _check(code)
    return OkResponse()
