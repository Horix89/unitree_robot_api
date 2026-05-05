from fastapi import APIRouter, Depends
from app.schemas import ConnectRequest, ConnectResponse, DisconnectResponse
from app.deps import get_robot_service
from app.services.robot_service import RobotService

router = APIRouter()


@router.post("/connect", response_model=ConnectResponse)
def connect(body: ConnectRequest, svc: RobotService = Depends(get_robot_service)):
    result = svc.connect(body.robot_type, body.network_interface)
    return ConnectResponse(
        success=True,
        robot_type=result["robot_type"],
        connected_at=result["connected_at"],
    )


@router.post("/disconnect", response_model=DisconnectResponse)
def disconnect(svc: RobotService = Depends(get_robot_service)):
    svc.disconnect()
    return DisconnectResponse(success=True)
