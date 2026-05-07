import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, Depends
from app.schemas import MoveRequest, OkResponse, ToggleRequest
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
    svc.start_move_loop(body.vx, body.vy, body.vyaw)
    return OkResponse()


@router.post("/stop", response_model=OkResponse)
async def stop(svc: RobotService = Depends(get_robot_service)):
    svc.cancel_move_loop()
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


@router.post("/damp", response_model=OkResponse)
async def damp(svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.damp)
    _check(code)
    return OkResponse()


@router.post("/handstand", response_model=OkResponse)
async def hand_stand(body: ToggleRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.hand_stand, body.enable)
    _check(code)
    return OkResponse()


@router.post("/freebound", response_model=OkResponse)
async def free_bound(body: ToggleRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.free_bound, body.enable)
    _check(code)
    return OkResponse()


@router.post("/freeavoid", response_model=OkResponse)
async def free_avoid(body: ToggleRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.free_avoid, body.enable)
    _check(code)
    return OkResponse()


@router.post("/walkupright", response_model=OkResponse)
async def walk_upright(body: ToggleRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.walk_upright, body.enable)
    _check(code)
    return OkResponse()


@router.post("/crossstep", response_model=OkResponse)
async def cross_step(body: ToggleRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.cross_step, body.enable)
    _check(code)
    return OkResponse()


@router.post("/freejump", response_model=OkResponse)
async def free_jump(body: ToggleRequest, svc: RobotService = Depends(get_robot_service)):
    gateway = svc.get_gateway()
    code = await _run(gateway.free_jump, body.enable)
    _check(code)
    return OkResponse()
