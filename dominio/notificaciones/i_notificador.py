from abc import ABC, abstractmethod


class INotificador(ABC):
    """Contrato base para todos los canales de notificación (del E1)."""

    @abstractmethod
    def enviar(self, destinatario: str, asunto: str, mensaje: str) -> bool:
        """Retorna True si el envío fue exitoso, False si falló."""
        ...
