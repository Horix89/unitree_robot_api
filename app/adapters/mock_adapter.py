"""MockAdapter: simula el SDK sin hardware. Útil para desarrollo y tests."""
from app.port import IRobotGateway

_GO2_ACTIONS = [
    "hello", "stretch", "dance1", "dance2", "heart",
    "left_flip", "back_flip", "front_flip",
    "balance_stand", "recovery_stand",
]

_G1_ACTIONS = [
    "wave_hand", "wave_hand_turn", "shake_hand",
    "high_five", "hug", "clap", "heart",
    "face_wave", "hands_up", "reject",
]


class MockAdapter(IRobotGateway):
    def __init__(self, robot_type: str = "go2"):
        self._robot_type = robot_type

    def initialize(self, network_interface: str) -> None:
        pass  # sin hardware, nada que inicializar

    def shutdown(self) -> None:
        pass

    def move(self, vx: float, vy: float, vyaw: float) -> int:
        return 0

    def stop(self) -> int:
        return 0

    def stand_up(self) -> int:
        return 0

    def sit_down(self) -> int:
        return 0

    def execute_action(self, name: str) -> int:
        return 0

    def get_available_actions(self) -> list[str]:
        return _GO2_ACTIONS if self._robot_type == "go2" else _G1_ACTIONS
