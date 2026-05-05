"""RobotService: gestiona el estado de conexión y despacha al adapter activo."""
import threading
from datetime import datetime, timezone
from typing import Optional

from app.port import IRobotGateway
from app.errors import RobotNotConnectedError, RobotAlreadyConnectedError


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

    def connect(self, robot_type: str, network_interface: str) -> dict:
        with self._lock:
            if self._connection_state == "connected":
                raise RobotAlreadyConnectedError()

            self._connection_state = "connecting"
            self._last_error = None

            gateway = self._build_gateway(robot_type)

            try:
                gateway.initialize(network_interface)
            except Exception as exc:
                self._connection_state = "error"
                self._last_error = str(exc)
                raise

            self._gateway = gateway
            self._robot_type = robot_type
            self._network_interface = network_interface
            self._connected_at = datetime.now(timezone.utc)
            self._connection_state = "connected"

            return self._status_dict()

    def disconnect(self) -> None:
        with self._lock:
            if self._connection_state != "connected":
                raise RobotNotConnectedError()

            try:
                self._gateway.shutdown()
            finally:
                self._gateway = None
                self._robot_type = None
                self._network_interface = None
                self._connected_at = None
                self._connection_state = "disconnected"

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
