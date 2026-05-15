from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Set


class EstadoRepartidor(Enum):
    DISPONIBLE = "DISPONIBLE"
    OCUPADO = "OCUPADO"
    INACTIVO = "INACTIVO"


@dataclass
class Repartidor:
    """Entidad del contexto de Operaciones (del E1, sin modificar su lógica)."""

    repartidor_id: str
    nombre: str
    capacidad_maxima: int
    estado: EstadoRepartidor = EstadoRepartidor.DISPONIBLE
    pedidos_activos: Set[str] = field(default_factory=set)

    @property
    def carga_actual(self) -> int:
        return len(self.pedidos_activos)

    @property
    def tiene_capacidad(self) -> bool:
        return (
            self.estado == EstadoRepartidor.DISPONIBLE
            and self.carga_actual < self.capacidad_maxima
        )

    def agregar_pedido(self, pedido_id: str) -> None:
        if not self.tiene_capacidad:
            raise ValueError(f"Repartidor {self.nombre} no tiene capacidad disponible.")
        self.pedidos_activos.add(pedido_id)
        if self.carga_actual >= self.capacidad_maxima:
            self.estado = EstadoRepartidor.OCUPADO

    def liberar_pedido(self, pedido_id: str) -> None:
        self.pedidos_activos.discard(pedido_id)
        if self.estado == EstadoRepartidor.OCUPADO:
            self.estado = EstadoRepartidor.DISPONIBLE

    def __repr__(self) -> str:
        return (
            f"Repartidor(id={self.repartidor_id}, nombre={self.nombre}, "
            f"estado={self.estado.value}, carga={self.carga_actual}/{self.capacidad_maxima})"
        )
