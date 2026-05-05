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
    def execute_action(self, name: str) -> int:
        """Ejecuta una acción predefinida por nombre."""

    @abstractmethod
    def get_available_actions(self) -> list[str]:
        """Retorna las acciones soportadas para este tipo de robot."""
