from typing import Dict, List, Optional

from dominio.pedidos.value_objects import IRepositorioPedidos
from dominio.pedidos.estado_pedido import EstadoPedido


class PedidoRepositoryMemoria(IRepositorioPedidos):
    """
    Patrón Repository — implementación en memoria.
    La lógica de negocio no sabe si los datos vienen de memoria, BD o API.
    Vincula A4 (Mantenibilidad): cambiar a BD real = reemplazar solo esta clase.
    Vincula A2 (Rendimiento): sin I/O externo garantiza latencia < 200ms.
    """

    def __init__(self):
        self._almacen: Dict[str, object] = {}

    def guardar(self, pedido) -> None:
        self._almacen[pedido.pedido_id] = pedido

    def obtener_por_id(self, pedido_id: str) -> Optional[object]:
        return self._almacen.get(pedido_id)

    def listar_pendientes(self) -> List:
        return [
            p for p in self._almacen.values()
            if p.estado == EstadoPedido.PENDIENTE_ASIGNACION
        ]

    def listar_todos(self) -> List:
        return list(self._almacen.values())
