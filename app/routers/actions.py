import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, Depends
from app.schemas import ActionsResponse, ActionResponse
from app.deps import get_robot_service
from app.services.robot_service import RobotService
from app.errors import SDKError

logger = logging.getLogger(__name__)
router = APIRouter()
_executor = ThreadPoolExecutor(max_workers=2)


async def _run(fn, *args):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, fn, *args)


@router.get("/actions", response_model=ActionsResponse)
def list_actions(svc: RobotService = Depends(get_robot_service)):
    logger.info("GET /actions")
    gateway = svc.get_gateway()
    available = gateway.get_available_actions()
    logger.debug("Available actions: %s", available)
    return ActionsResponse(
        robot_type=svc.status()["robot_type"],
        actions=available,
    )


@router.post("/action/{action_name}", response_model=ActionResponse)
async def execute_action(
    action_name: str,
    svc: RobotService = Depends(get_robot_service),
):
    logger.info("POST /action/%s", action_name)
    gateway = svc.get_gateway()
    # ActionNotSupportedError se propaga al handler global en main.py
    code = await _run(gateway.execute_action, action_name)
    logger.debug("action=%s sdk_code=%s", action_name, code)
    if code != 0:
        logger.error("Action %s failed with sdk_code=%s", action_name, code)
        raise SDKError(code)
    logger.info("Action %s completed successfully", action_name)
    return ActionResponse(success=True, action=action_name)
