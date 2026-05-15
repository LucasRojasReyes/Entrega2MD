from typing import Dict, List, Optional

from dominio.pedidos.value_objects import IRepositorioRepartidores


class RepartidorRepositoryMemoria(IRepositorioRepartidores):
    """
    Patrón Repository — implementación en memoria para Repartidores.
    ServicioAsignacion llama obtener_disponibles() sin conocer la implementación.
    """

    def __init__(self):
        self._almacen: Dict[str, object] = {}

    def guardar(self, repartidor) -> None:
        self._almacen[repartidor.repartidor_id] = repartidor

    def obtener_disponibles(self) -> List:
        return [r for r in self._almacen.values() if r.tiene_capacidad]

    def obtener_por_id(self, repartidor_id: str) -> Optional[object]:
        return self._almacen.get(repartidor_id)

    def listar_todos(self) -> List:
        return list(self._almacen.values())

    def eliminar(self, repartidor_id: str) -> bool:
        if repartidor_id in self._almacen:
            del self._almacen[repartidor_id]
            return True
        return False
