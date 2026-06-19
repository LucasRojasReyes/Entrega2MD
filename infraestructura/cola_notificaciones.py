import queue
from dataclasses import dataclass
from typing import Any, Optional

MAX_REINTENTOS = 3

@dataclass
class MensajeEvento:
    evento: str
    payload: Any
    reintentos: int = 0

class ColaNotificaciones:
    def __init__(self):
        self._cola = queue.Queue()
        self._dlq = []

    def publicar(self, evento: str, payload: Any):
        msg = MensajeEvento(evento=evento, payload=payload)
        self._cola.put(msg)

    def consumir(self, timeout: int = 1) -> Optional[MensajeEvento]:
        try:
            return self._cola.get(timeout=timeout)
        except queue.Empty:
            return None

    def reintentar_o_dlq(self, msg: MensajeEvento):
        msg.reintentos += 1
        if msg.reintentos < MAX_REINTENTOS:
            self._cola.put(msg)
        else:
            self._dlq.append(msg)

    def estado(self):
        return {
            "pendientes": self._cola.qsize(),
            "dlq": len(self._dlq),
            "dlq_mensajes": [
                {"evento": m.evento, "payload": m.payload} for m in self._dlq
            ]
        }

cola_global = ColaNotificaciones()
