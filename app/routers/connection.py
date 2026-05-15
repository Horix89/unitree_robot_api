import logging
from fastapi import APIRouter, Depends
from app.schemas import ConnectRequest, ConnectResponse, DisconnectResponse
from app.deps import get_robot_service
from app.services.robot_service import RobotService
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/connect", response_model=ConnectResponse)
def connect(body: ConnectRequest, svc: RobotService = Depends(get_robot_service)):
    iface = body.network_interface or settings.network_interface
    logger.info("POST /connect robot_type=%s interface=%s", body.robot_type, iface)
    result = svc.connect(body.robot_type, iface)
    logger.info("Connected successfully at %s", result["connected_at"])
    return ConnectResponse(
        success=True,
        robot_type=result["robot_type"],
        connected_at=result["connected_at"],
    )


@router.post("/disconnect", response_model=DisconnectResponse)
def disconnect(svc: RobotService = Depends(get_robot_service)):
    logger.info("POST /disconnect")
    svc.disconnect()
    logger.info("Disconnected successfully")
    return DisconnectResponse(success=True)
