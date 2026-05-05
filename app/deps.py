"""Dependency injection: expone el RobotService singleton a los routers."""
from typing import Annotated
from fastapi import Depends
from app.services.robot_service import RobotService

_robot_service: RobotService | None = None


def init_robot_service(use_mock: bool) -> None:
    global _robot_service
    _robot_service = RobotService(use_mock=use_mock)


def get_robot_service() -> RobotService:
    return _robot_service
