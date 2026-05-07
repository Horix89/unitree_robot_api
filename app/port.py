from abc import ABC, abstractmethod


class IRobotGateway(ABC):

    @abstractmethod
    def initialize(self, network_interface: str) -> None:
        """Inicializa DDS y crea los clientes SDK."""

    @abstractmethod
    def shutdown(self) -> None:
        """Libera recursos del SDK."""

    @abstractmethod
    def move(self, vx: float, vy: float, vyaw: float) -> int:
        """Envía comando de movimiento. Retorna código SDK (0 = OK)."""

    @abstractmethod
    def stop(self) -> int:
        """Detiene el movimiento."""

    @abstractmethod
    def stand_up(self) -> int:
        """Ordena al robot pararse."""

    @abstractmethod
    def sit_down(self) -> int:
        """Ordena al robot sentarse/agacharse."""

    @abstractmethod
    def damp(self) -> int:
        """Corta la potencia de motores (modo seguro)."""

    @abstractmethod
    def hand_stand(self, enable: bool) -> int:
        """Activa/desactiva postura en dos patas traseras."""

    @abstractmethod
    def free_bound(self, enable: bool) -> int:
        """Activa/desactiva modo salto libre."""

    @abstractmethod
    def free_avoid(self, enable: bool) -> int:
        """Activa/desactiva modo evasión libre."""

    @abstractmethod
    def walk_upright(self, enable: bool) -> int:
        """Activa/desactiva caminar erguido."""

    @abstractmethod
    def cross_step(self, enable: bool) -> int:
        """Activa/desactiva paso cruzado."""

    @abstractmethod
    def free_jump(self, enable: bool) -> int:
        """Activa/desactiva salto libre."""

    @abstractmethod
    def execute_action(self, name: str) -> int:
        """Ejecuta una acción predefinida por nombre."""

    @abstractmethod
    def get_available_actions(self) -> list[str]:
        """Retorna las acciones soportadas para este tipo de robot."""
