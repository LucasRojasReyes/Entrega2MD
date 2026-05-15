from dominio.notificaciones.i_notificador import INotificador


class NotificacionService:
    """
    Service Layer — CU4 (notificar cliente).
    Se dispara internamente tras cambios de estado; no expuesto como endpoint público.
    Candidato a serverless (AWS Lambda): stateless, asíncrono, event-driven.
    """

    def __init__(self, notificador: INotificador):
        self._notificador = notificador  # inyectado — intercambiable sin tocar este servicio

    def notificar_cliente(self, pedido_id: str, contacto: str, nuevo_estado: str) -> bool:
        asunto = f"Actualización de tu pedido #{pedido_id[:8]}"
        mensaje = (
            f"Tu pedido ha cambiado al estado: {nuevo_estado}. "
            "Gracias por confiar en nosotros."
        )
        return self._notificador.enviar(contacto, asunto, mensaje)
