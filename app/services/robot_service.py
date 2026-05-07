"""RobotService: gestiona el estado de conexión y despacha al adapter activo."""
import asyncio
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Optional

from app.port import IRobotGateway
from app.errors import RobotNotConnectedError, RobotAlreadyConnectedError

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=1)


async def _move_loop(gateway: IRobotGateway, vx: float, vy: float, vyaw: float, interval: float) -> None:
    loop = asyncio.get_event_loop()
    try:
        while True:
            await loop.run_in_executor(_executor, gateway.move, vx, vy, vyaw)
            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        pass


class RobotService:
    def __init__(self, use_mock: bool = False):
        self._use_mock = use_mock
        self._gateway: Optional[IRobotGateway] = None
        self._robot_type: Optional[str] = None
        self._network_interface: Optional[str] = None
        self._connected_at: Optional[datetime] = None
        self._connection_state: str = "disconnected"
        self._last_error: Optional[str] = None
        self._lock = threading.Lock()
        self._move_task: Optional[asyncio.Task] = None

    def connect(self, robot_type: str, network_interface: str) -> dict:
        with self._lock:
            if self._connection_state == "connected":
                raise RobotAlreadyConnectedError()

            logger.info("Connecting robot_type=%s interface=%s", robot_type, network_interface)
            self._connection_state = "connecting"
            self._last_error = None

            gateway = self._build_gateway(robot_type)

            try:
                gateway.initialize(network_interface)
            except Exception as exc:
                self._connection_state = "error"
                self._last_error = str(exc)
                logger.error("gateway.initialize failed: %s", exc, exc_info=True)
                raise

            self._gateway = gateway
            self._robot_type = robot_type
            self._network_interface = network_interface
            self._connected_at = datetime.now(timezone.utc)
            self._connection_state = "connected"
            logger.info("Robot connected: type=%s interface=%s", robot_type, network_interface)

            return self._status_dict()

    def start_move_loop(self, vx: float, vy: float, vyaw: float, interval: float = 0.1) -> None:
        gateway = self.get_gateway()
        self.cancel_move_loop()
        self._move_task = asyncio.ensure_future(_move_loop(gateway, vx, vy, vyaw, interval))

    def cancel_move_loop(self) -> None:
        if self._move_task and not self._move_task.done():
            self._move_task.cancel()
        self._move_task = None

    def disconnect(self) -> None:
        with self._lock:
            if self._connection_state != "connected":
                raise RobotNotConnectedError()

            logger.info("Disconnecting robot")
            self.cancel_move_loop()

            try:
                self._gateway.shutdown()
            except Exception as exc:
                logger.error("gateway.shutdown error: %s", exc, exc_info=True)
                raise
            finally:
                self._gateway = None
                self._robot_type = None
                self._network_interface = None
                self._connected_at = None
                self._connection_state = "disconnected"
                logger.info("Robot disconnected")

    def get_gateway(self) -> IRobotGateway:
        if self._connection_state != "connected" or self._gateway is None:
            raise RobotNotConnectedError()
        return self._gateway

    def status(self) -> dict:
        return self._status_dict()

    # ─── private ─────────────────────────────────────────────────────────────

    def _build_gateway(self, robot_type: str) -> IRobotGateway:
        if self._use_mock:
            from app.adapters.mock_adapter import MockAdapter
            return MockAdapter(robot_type)
        if robot_type == "go2":
            from app.adapters.go2_adapter import Go2Adapter
            return Go2Adapter()
        if robot_type == "g1":
            from app.adapters.g1_adapter import G1Adapter
            return G1Adapter()
        raise ValueError(f"Unknown robot_type: {robot_type}")

    def _status_dict(self) -> dict:
        return {
            "connection_state": self._connection_state,
            "robot_type": self._robot_type,
            "network_interface": self._network_interface,
            "connected_at": self._connected_at.isoformat() if self._connected_at else None,
            "last_error": self._last_error,
        }
