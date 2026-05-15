from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid

from dominio.pedidos.estado_pedido import EstadoPedido
from dominio.pedidos.value_objects import (
    TipoEntrega, TipoCarga, CanalOrigen,
    Direccion, Destinatario, InfoLogistica,
)


@dataclass
class Pedido:
    """Aggregate Root — Gestión de Pedidos (Core Domain)."""

    pedido_id: str
    canal_origen: CanalOrigen
    origen: Direccion
    destino: Direccion
    destinatario: Destinatario
    tipo_entrega: TipoEntrega
    logistica: InfoLogistica
    ventana_tiempo: Optional[str] = None
    estado: EstadoPedido = field(default=EstadoPedido.CREADO)
    repartidor_id: Optional[str] = None
    historial_eventos: list = field(default_factory=list)
    fecha_creacion: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        self._registrar_evento("Pedido creado desde canal: " + self.canal_origen.value)

    def validar(self) -> None:
        if self.estado != EstadoPedido.CREADO:
            raise ValueError(
                f"Solo se puede validar un pedido en estado CREADO. "
                f"Estado actual: {self.estado.value}"
            )
        self.estado = EstadoPedido.VALIDADO
        self._registrar_evento("Pedido validado correctamente.")

    def marcar_pendiente_asignacion(self) -> None:
        if self.estado != EstadoPedido.VALIDADO:
            raise ValueError("El pedido debe estar VALIDADO para quedar pendiente.")
        self.estado = EstadoPedido.PENDIENTE_ASIGNACION
        self._registrar_evento("Pedido en espera de repartidor.")

    def asignar(self, repartidor_id: str) -> None:
        estados_validos = {EstadoPedido.PENDIENTE_ASIGNACION, EstadoPedido.REPROGRAMADO}
        if self.estado not in estados_validos:
            raise ValueError(f"No se puede asignar desde el estado: {self.estado.value}")
        self.repartidor_id = repartidor_id
        self.estado = EstadoPedido.ASIGNADO
        self._registrar_evento(f"Asignado al repartidor {repartidor_id}.")

    def iniciar_ruta(self) -> None:
        if self.estado != EstadoPedido.ASIGNADO:
            raise ValueError("El pedido debe estar ASIGNADO para iniciar ruta.")
        self.estado = EstadoPedido.EN_RUTA
        self._registrar_evento("Repartidor inició la entrega.")

    def marcar_entregado(self) -> None:
        if self.estado != EstadoPedido.EN_RUTA:
            raise ValueError("Solo se puede marcar como entregado si está EN_RUTA.")
        self.estado = EstadoPedido.ENTREGADO
        self._registrar_evento("Entrega confirmada exitosamente.")

    def cancelar(self, motivo: str) -> None:
        if self.estado == EstadoPedido.ENTREGADO:
            raise ValueError("No se puede cancelar un pedido ya entregado.")
        self.estado = EstadoPedido.CANCELADO
        self._registrar_evento(f"Cancelado. Motivo: {motivo}")

    def _registrar_evento(self, descripcion: str) -> None:
        self.historial_eventos.append({
            "timestamp": datetime.now().isoformat(),
            "descripcion": descripcion,
            "estado": self.estado.value,
        })

    def __repr__(self) -> str:
        return f"Pedido(id={self.pedido_id[:8]}..., estado={self.estado.value})"


class PedidoBuilder:
    """Patrón Builder (del E1) — reutilizado sin modificar su lógica."""

    def __init__(self):
        self._canal = None
        self._origen = None
        self._destino = None
        self._destinatario = None
        self._tipo_entrega = None
        self._logistica = None
        self._ventana_tiempo = None

    def con_canal(self, canal: CanalOrigen) -> "PedidoBuilder":
        self._canal = canal
        return self

    def con_origen(self, calle: str, numero: str, ciudad: str, region: str) -> "PedidoBuilder":
        self._origen = Direccion(calle=calle, numero=numero, ciudad=ciudad, region=region)
        return self

    def con_destino(self, calle: str, numero: str, ciudad: str, region: str) -> "PedidoBuilder":
        self._destino = Direccion(calle=calle, numero=numero, ciudad=ciudad, region=region)
        return self

    def con_destinatario(self, nombre: str, telefono: str, email: str = None) -> "PedidoBuilder":
        self._destinatario = Destinatario(nombre=nombre, telefono=telefono, email=email)
        return self

    def con_tipo_entrega(self, tipo: TipoEntrega, ventana: str = None) -> "PedidoBuilder":
        self._tipo_entrega = tipo
        self._ventana_tiempo = ventana
        return self

    def con_logistica(self, tipo_carga: TipoCarga, peso_kg: float, volumen_m3: float = None) -> "PedidoBuilder":
        self._logistica = InfoLogistica(
            tipo_carga=tipo_carga, peso_kg=peso_kg, volumen_m3=volumen_m3
        )
        return self

    def construir(self) -> Pedido:
        campos_requeridos = {
            "canal": self._canal,
            "origen": self._origen,
            "destino": self._destino,
            "destinatario": self._destinatario,
            "tipo_entrega": self._tipo_entrega,
            "logistica": self._logistica,
        }
        faltantes = [k for k, v in campos_requeridos.items() if v is None]
        if faltantes:
            raise ValueError(f"Pedido incompleto. Campos faltantes: {faltantes}")
        return Pedido(
            pedido_id=str(uuid.uuid4()),
            canal_origen=self._canal,
            origen=self._origen,
            destino=self._destino,
            destinatario=self._destinatario,
            tipo_entrega=self._tipo_entrega,
            logistica=self._logistica,
            ventana_tiempo=self._ventana_tiempo,
        )
