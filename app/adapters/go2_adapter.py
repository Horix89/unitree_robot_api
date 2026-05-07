"""Go2Adapter: envuelve SportClient del SDK de Unitree.

Requiere que unitree_sdk2py esté instalado y el robot conectado por LAN.
"""
from app.port import IRobotGateway
from app.errors import ActionNotSupportedError

# Mapeo nombre REST → método del SportClient
_ACTION_MAP: dict[str, str] = {
    "hello":          "Hello",
    "stretch":        "Stretch",
    "dance1":         "Dance1",
    "dance2":         "Dance2",
    "heart":          "Heart",
    "left_flip":      "LeftFlip",
    "back_flip":      "BackFlip",
    "front_flip":     "FrontFlip",
    "balance_stand":  "BalanceStand",
    "recovery_stand": "RecoveryStand",
    "free_walk":      "FreeWalk",
}


class Go2Adapter(IRobotGateway):
    def __init__(self):
        self._client = None

    def initialize(self, network_interface: str) -> None:
        from unitree_sdk2py.core.channel import ChannelFactoryInitialize
        from unitree_sdk2py.go2.sport.sport_client import SportClient

        ChannelFactoryInitialize(0, network_interface)

        self._client = SportClient()
        self._client.SetTimeout(10.0)
        self._client.Init()

    def shutdown(self) -> None:
        self._client = None

    def move(self, vx: float, vy: float, vyaw: float) -> int:
        # Move() usa _CallNoReply — fire-and-forget, no bloquea el event loop
        return self._client.Move(vx, vy, vyaw)

    def stop(self) -> int:
        return self._client.StopMove()

    def stand_up(self) -> int:
        return self._client.StandUp()

    def sit_down(self) -> int:
        return self._client.StandDown()

    def damp(self) -> int:
        return self._client.Damp()

    def hand_stand(self, enable: bool) -> int:
        return self._client.HandStand(enable)

    def free_bound(self, enable: bool) -> int:
        return self._client.FreeBound(enable)

    def free_avoid(self, enable: bool) -> int:
        return self._client.FreeAvoid(enable)

    def walk_upright(self, enable: bool) -> int:
        return self._client.WalkUpright(enable)

    def cross_step(self, enable: bool) -> int:
        return self._client.CrossStep(enable)

    def free_jump(self, enable: bool) -> int:
        return self._client.FreeJump(enable)

    def execute_action(self, name: str) -> int:
        method_name = _ACTION_MAP.get(name)
        if not method_name:
            raise ActionNotSupportedError(name, list(_ACTION_MAP.keys()))
        return getattr(self._client, method_name)()

    def get_available_actions(self) -> list[str]:
        return list(_ACTION_MAP.keys())
