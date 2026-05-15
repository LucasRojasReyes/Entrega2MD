from dominio.notificaciones.i_notificador import INotificador


class _APISMSExterno:
    """Simula el SDK de Twilio."""

    def messages_create(self, to_number: str, from_number: str, body: str) -> dict:
        print(f"  [API SMS] -> Para: {to_number} | SMS: {body[:80]}...")
        return {"sid": "SM_FAKE_123", "status": "queued", "to": to_number}


class SMSAdapter(INotificador):
    """Adapter Twilio simulado (del E1) — adapta INotificador a la API externa."""

    NUMERO_ORIGEN = "+56900000000"

    def __init__(self):
        self._api = _APISMSExterno()

    def enviar(self, destinatario: str, asunto: str, mensaje: str) -> bool:
        texto_sms = f"[{asunto}] {mensaje}"[:160]
        resultado = self._api.messages_create(
            to_number=destinatario,
            from_number=self.NUMERO_ORIGEN,
            body=texto_sms,
        )
        return resultado.get("status") == "queued"
