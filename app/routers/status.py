from fastapi import APIRouter, Depends
from app.schemas import StatusResponse
from app.deps import get_robot_service
from app.services.robot_service import RobotService

router = APIRouter()


@router.get("/status", response_model=StatusResponse)
def status(svc: RobotService = Depends(get_robot_service)):
    return StatusResponse(**svc.status())
