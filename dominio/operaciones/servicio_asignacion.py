from __future__ import annotations
from typing import Optional

from dominio.pedidos.value_objects import IRepositorioPedidos, IRepositorioRepartidores
from dominio.pedidos.estado_pedido import EstadoPedido


class ServicioAsignacion:
    """Servicio de dominio para asignación automática (del E1, sin modificar su lógica)."""

    def __init__(
        self,
        repo_pedidos: IRepositorioPedidos,
        repo_repartidores: IRepositorioRepartidores,
    ):
        self._pedidos = repo_pedidos
        self._repartidores = repo_repartidores

    def asignar_automaticamente(self, pedido_id: str):
        pedido = self._pedidos.obtener_por_id(pedido_id)
        if pedido is None:
            raise ValueError(f"Pedido {pedido_id} no encontrado.")

        if pedido.estado != EstadoPedido.PENDIENTE_ASIGNACION:
            raise ValueError(
                f"El pedido debe estar PENDIENTE_ASIGNACION. "
                f"Estado actual: {pedido.estado.value}"
            )

        repartidores_disponibles = self._repartidores.obtener_disponibles()
        if not repartidores_disponibles:
            return None

        repartidor = repartidores_disponibles[0]
        pedido.asignar(repartidor.repartidor_id)
        repartidor.agregar_pedido(pedido.pedido_id)

        self._pedidos.guardar(pedido)
        self._repartidores.guardar(repartidor)

        return repartidor
