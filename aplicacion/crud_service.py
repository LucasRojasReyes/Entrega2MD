from dominio.pedidos.value_objects import IRepositorioRepartidores
from dominio.operaciones.repartidor import Repartidor, EstadoRepartidor

_ROLES_ADMIN = {"administrador"}
_ROLES_LEER = {"administrador", "operador", "repartidor"}


class CrudRepartidorService:
    """
    Service Layer — CRUD de Repartidores.
    Expone operaciones de gestión con validación de rol centralizada.
    """

    def __init__(self, repo_repartidores: IRepositorioRepartidores):
        self._repo = repo_repartidores

    def crear(self, data: dict, rol: str) -> dict:
        if rol not in _ROLES_ADMIN:
            raise PermissionError(f"Rol '{rol}' no autorizado para crear repartidores.")

        if not data.get("repartidor_id") or not data.get("nombre"):
            raise ValueError("Campos obligatorios: repartidor_id, nombre, capacidad_maxima.")

        try:
            capacidad = int(data["capacidad_maxima"])
        except (KeyError, ValueError, TypeError):
            raise ValueError("capacidad_maxima debe ser un entero positivo.")

        if self._repo.obtener_por_id(data["repartidor_id"]) is not None:
            raise ValueError(f"Ya existe un repartidor con id '{data['repartidor_id']}'.")

        repartidor = Repartidor(
            repartidor_id=data["repartidor_id"],
            nombre=data["nombre"],
            capacidad_maxima=capacidad,
        )
        self._repo.guardar(repartidor)
        return self._serializar(repartidor)

    def listar(self, rol: str) -> list:
        if rol not in _ROLES_LEER:
            raise PermissionError(f"Rol '{rol}' no autorizado.")
        return [self._serializar(r) for r in self._repo.listar_todos()]

    def obtener(self, repartidor_id: str, rol: str) -> dict:
        if rol not in _ROLES_LEER:
            raise PermissionError(f"Rol '{rol}' no autorizado.")
        r = self._repo.obtener_por_id(repartidor_id)
        if r is None:
            raise KeyError(f"Repartidor '{repartidor_id}' no encontrado.")
        return self._serializar(r)

    def actualizar(self, repartidor_id: str, data: dict, rol: str) -> dict:
        if rol not in _ROLES_ADMIN:
            raise PermissionError(f"Rol '{rol}' no autorizado para actualizar repartidores.")
        r = self._repo.obtener_por_id(repartidor_id)
        if r is None:
            raise KeyError(f"Repartidor '{repartidor_id}' no encontrado.")

        if "nombre" in data:
            r.nombre = data["nombre"]
        if "capacidad_maxima" in data:
            r.capacidad_maxima = int(data["capacidad_maxima"])
        if "estado" in data:
            try:
                r.estado = EstadoRepartidor[data["estado"]]
            except KeyError:
                raise ValueError(f"Estado inválido: '{data['estado']}'.")

        self._repo.guardar(r)
        return self._serializar(r)

    def eliminar(self, repartidor_id: str, rol: str) -> None:
        if rol not in _ROLES_ADMIN:
            raise PermissionError(f"Rol '{rol}' no autorizado para eliminar repartidores.")
        if self._repo.obtener_por_id(repartidor_id) is None:
            raise KeyError(f"Repartidor '{repartidor_id}' no encontrado.")
        self._repo.eliminar(repartidor_id)

    def _serializar(self, r: Repartidor) -> dict:
        return {
            "repartidor_id": r.repartidor_id,
            "nombre": r.nombre,
            "capacidad_maxima": r.capacidad_maxima,
            "estado": r.estado.value,
            "carga_actual": r.carga_actual,
            "tiene_capacidad": r.tiene_capacidad,
        }
