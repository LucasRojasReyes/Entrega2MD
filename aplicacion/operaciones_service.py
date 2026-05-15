from dominio.operaciones.servicio_asignacion import ServicioAsignacion
from dominio.pedidos.value_objects import IRepositorioPedidos

_ROLES_ASIGNAR = {"operador", "administrador"}


class OperacionesService:
    """
    Service Layer — CU3 (asignación automática).
    Orquesta ServicioAsignacion del dominio y centraliza validación de rol.
    """

    def __init__(self, servicio_asignacion: ServicioAsignacion, repo_pedidos: IRepositorioPedidos):
        self._asignacion = servicio_asignacion
        self._repo_pedidos = repo_pedidos

    def asignar_automatico(self, pedido_id: str, rol: str) -> dict:
        if rol not in _ROLES_ASIGNAR:
            raise PermissionError(f"Rol '{rol}' no autorizado para asignar pedidos.")

        repartidor = self._asignacion.asignar_automaticamente(pedido_id)

        if repartidor is None:
            return {
                "pedido_id": pedido_id,
                "asignado": False,
                "mensaje": "Sin repartidores disponibles.",
            }

        pedido = self._repo_pedidos.obtener_por_id(pedido_id)
        return {
            "pedido_id": pedido_id,
            "asignado": True,
            "repartidor_id": repartidor.repartidor_id,
            "repartidor_nombre": repartidor.nombre,
            "estado": pedido.estado.value,
        }
