from datetime import datetime
from dominio.notificaciones.i_notificador import INotificador


class _APICorreoExterno:
    """Simula el SDK de un proveedor de correo (ej. SendGrid)."""

    def send_mail(self, to_address: str, subject: str, body: str) -> dict:
        print(f"  [API Email] -> Para: {to_address} | Asunto: '{subject}'")
        return {"status": "sent", "provider": "SendGrid", "timestamp": datetime.now().isoformat()}


class EmailAdapter(INotificador):
    """Adapter SendGrid simulado (del E1) — adapta INotificador a la API externa."""

    def __init__(self):
        self._api = _APICorreoExterno()

    def enviar(self, destinatario: str, asunto: str, mensaje: str) -> bool:
        resultado = self._api.send_mail(
            to_address=destinatario,
            subject=asunto,
            body=mensaje,
        )
        return resultado.get("status") == "sent"
