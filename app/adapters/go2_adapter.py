"""Go2Adapter: envuelve SportClient del SDK de Unitree.

Requiere que unitree_sdk2py esté instalado y el robot conectado por LAN.
"""
import logging
from app.port import IRobotGateway
from app.errors import ActionNotSupportedError

logger = logging.getLogger(__name__)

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

        logger.info("Go2: ChannelFactoryInitialize interface=%s", network_interface)
        ChannelFactoryInitialize(0, network_interface)

        logger.debug("Go2: creating SportClient")
        self._client = SportClient()
        self._client.SetTimeout(10.0)
        self._client.Init()
        logger.info("Go2: SportClient initialized")

    def shutdown(self) -> None:
        logger.info("Go2: shutdown")
        self._client = None

    def move(self, vx: float, vy: float, vyaw: float) -> int:
        logger.debug("Go2: Move vx=%s vy=%s vyaw=%s", vx, vy, vyaw)
        code = self._client.Move(vx, vy, vyaw)
        logger.debug("Go2: Move returned %s", code)
        return code

    def stop(self) -> int:
        logger.info("Go2: StopMove")
        code = self._client.StopMove()
        logger.debug("Go2: StopMove returned %s", code)
        return code

    def stand_up(self) -> int:
        logger.info("Go2: StandUp")
        code = self._client.StandUp()
        logger.debug("Go2: StandUp returned %s", code)
        return code

    def sit_down(self) -> int:
        logger.info("Go2: StandDown")
        code = self._client.StandDown()
        logger.debug("Go2: StandDown returned %s", code)
        return code

    def damp(self) -> int:
        logger.info("Go2: Damp")
        code = self._client.Damp()
        logger.debug("Go2: Damp returned %s", code)
        return code

    def hand_stand(self, enable: bool) -> int:
        logger.info("Go2: HandStand enable=%s", enable)
        code = self._client.HandStand(enable)
        logger.debug("Go2: HandStand returned %s", code)
        return code

    def free_bound(self, enable: bool) -> int:
        logger.info("Go2: FreeBound enable=%s", enable)
        code = self._client.FreeBound(enable)
        logger.debug("Go2: FreeBound returned %s", code)
        return code

    def free_avoid(self, enable: bool) -> int:
        logger.info("Go2: FreeAvoid enable=%s", enable)
        code = self._client.FreeAvoid(enable)
        logger.debug("Go2: FreeAvoid returned %s", code)
        return code

    def walk_upright(self, enable: bool) -> int:
        logger.info("Go2: WalkUpright enable=%s", enable)
        code = self._client.WalkUpright(enable)
        logger.debug("Go2: WalkUpright returned %s", code)
        return code

    def cross_step(self, enable: bool) -> int:
        logger.info("Go2: CrossStep enable=%s", enable)
        code = self._client.CrossStep(enable)
        logger.debug("Go2: CrossStep returned %s", code)
        return code

    def free_jump(self, enable: bool) -> int:
        logger.info("Go2: FreeJump enable=%s", enable)
        code = self._client.FreeJump(enable)
        logger.debug("Go2: FreeJump returned %s", code)
        return code

    def execute_action(self, name: str) -> int:
        method_name = _ACTION_MAP.get(name)
        if not method_name:
            raise ActionNotSupportedError(name, list(_ACTION_MAP.keys()))
        logger.info("Go2: execute_action %s -> SportClient.%s()", name, method_name)
        code = getattr(self._client, method_name)()
        logger.debug("Go2: %s returned %s", method_name, code)
        return code

    def get_available_actions(self) -> list[str]:
        return list(_ACTION_MAP.keys())
