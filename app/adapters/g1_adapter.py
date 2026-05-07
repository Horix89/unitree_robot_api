"""G1Adapter: envuelve LocoClient + G1ArmActionClient del SDK de Unitree.

Requiere que unitree_sdk2py esté instalado y el robot conectado por LAN.

Nota: LocoClient.Move() es un RPC bloqueante (~100ms). En los routers
      debe llamarse siempre dentro de run_in_executor para no bloquear
      el event loop de FastAPI.
"""
import logging
from typing import Callable
from app.port import IRobotGateway
from app.errors import ActionNotSupportedError

logger = logging.getLogger(__name__)

# IDs del action_map real del SDK (g1_arm_action_client.py)
_ARM_ACTION_IDS: dict[str, int] = {
    "release_arm":    0,
    "shake_hand_arm": 1,
    "high_five":      2,
    "hug":            3,
    "high_wave":      4,
    "clap":           5,
    "face_wave":      6,
    "left_kiss":      7,
    "heart":          8,
    "right_heart":    9,
    "hands_up":      10,
    "x_ray":         11,
    "right_hand_up": 12,
    "reject":        13,
    "right_kiss":    14,
    "two_hand_kiss": 15,
}

# Acciones del LocoClient (métodos directos)
_LOCO_ACTIONS: dict[str, Callable] = {}  # se llena en initialize()


class G1Adapter(IRobotGateway):
    def __init__(self):
        self._loco = None
        self._arm = None

    def initialize(self, network_interface: str) -> None:
        from unitree_sdk2py.core.channel import ChannelFactoryInitialize
        from unitree_sdk2py.g1.loco.g1_loco_client import LocoClient
        from unitree_sdk2py.g1.arm.g1_arm_action_client import G1ArmActionClient

        logger.info("G1: ChannelFactoryInitialize interface=%s", network_interface)
        ChannelFactoryInitialize(0, network_interface)

        logger.debug("G1: creating LocoClient")
        self._loco = LocoClient()
        self._loco.SetTimeout(10.0)
        self._loco.Init()
        logger.info("G1: LocoClient initialized")

        logger.debug("G1: creating G1ArmActionClient")
        self._arm = G1ArmActionClient()
        self._arm.SetTimeout(10.0)
        self._arm.Init()
        logger.info("G1: G1ArmActionClient initialized")

    def shutdown(self) -> None:
        logger.info("G1: shutdown")
        self._loco = None
        self._arm = None

    def move(self, vx: float, vy: float, vyaw: float) -> int:
        logger.debug("G1: Move vx=%s vy=%s vyaw=%s", vx, vy, vyaw)
        code = self._loco.Move(vx, vy, vyaw)
        logger.debug("G1: Move returned %s", code)
        return code

    def stop(self) -> int:
        logger.info("G1: StopMove")
        code = self._loco.StopMove()
        logger.debug("G1: StopMove returned %s", code)
        return code

    def stand_up(self) -> int:
        logger.info("G1: Squat2StandUp")
        code = self._loco.Squat2StandUp()
        logger.debug("G1: Squat2StandUp returned %s", code)
        return code

    def sit_down(self) -> int:
        logger.info("G1: Sit")
        code = self._loco.Sit()
        logger.debug("G1: Sit returned %s", code)
        return code

    def execute_action(self, name: str) -> int:
        loco_actions: dict[str, Callable] = {
            "wave_hand":      self._loco.WaveHand,
            "wave_hand_turn": lambda: self._loco.WaveHand(turn_flag=True),
            "shake_hand":     self._loco.ShakeHand,
            "high_stand":     self._loco.HighStand,
            "low_stand":      self._loco.LowStand,
        }

        if name in loco_actions:
            logger.info("G1: execute_action %s (loco)", name)
            code = loco_actions[name]()
            logger.debug("G1: %s returned %s", name, code)
            return code

        if name in _ARM_ACTION_IDS:
            action_id = _ARM_ACTION_IDS[name]
            logger.info("G1: execute_action %s (arm, id=%s)", name, action_id)
            code = self._arm.ExecuteAction(action_id)
            logger.debug("G1: ExecuteAction(%s) returned %s", action_id, code)
            return code

        raise ActionNotSupportedError(name, self.get_available_actions())

    def get_available_actions(self) -> list[str]:
        loco = ["wave_hand", "wave_hand_turn", "shake_hand", "high_stand", "low_stand"]
        arm = list(_ARM_ACTION_IDS.keys())
        return loco + arm
