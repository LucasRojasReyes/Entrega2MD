from dominio.pedidos.pedido import Pedido, PedidoBuilder
from dominio.pedidos.value_objects import (
    CanalOrigen, TipoEntrega, TipoCarga, IRepositorioPedidos,
)
from dominio.pedidos.validacion_facade import ValidacionFacade

# Roles autorizados por operación — vincula A3 (Seguridad)
_ROLES_CREAR = {"operador", "administrador", "externo"}
_ROLES_VALIDAR = {"operador", "administrador"}
_ROLES_LEER = {"operador", "administrador", "repartidor"}


class PedidoService:
    """
    Service Layer — CU1 (crear pedido) y CU2 (validar pedido).
    El Controller solo llama al Service y serializa la respuesta JSON.
    La validación de roles se centraliza aquí → vincula A3.
    """

    def __init__(self, repo_pedidos: IRepositorioPedidos, facade: ValidacionFacade):
        self._repo = repo_pedidos
        self._facade = facade

    # ── CU1: Crear pedido ────────────────────────────────────────────────────

    def crear_pedido(self, data: dict, rol: str) -> dict:
        if rol not in _ROLES_CREAR:
            raise PermissionError(f"Rol '{rol}' no autorizado para crear pedidos.")

        try:
            canal = CanalOrigen[data["canal"]]
            tipo_entrega = TipoEntrega[data["tipo_entrega"]]
            tipo_carga = TipoCarga[data["logistica"]["tipo_carga"]]
        except KeyError as e:
            raise ValueError(f"Valor inválido o campo faltante: {e}")

        try:
            pedido = (
                PedidoBuilder()
                .con_canal(canal)
                .con_origen(**data["origen"])
                .con_destino(**data["destino"])
                .con_destinatario(**data["destinatario"])
                .con_tipo_entrega(tipo_entrega, data.get("ventana_tiempo"))
                .con_logistica(
                    tipo_carga=tipo_carga,
                    peso_kg=float(data["logistica"]["peso_kg"]),
                    volumen_m3=data["logistica"].get("volumen_m3"),
                )
                .construir()
            )
        except (TypeError, ValueError) as e:
            raise ValueError(str(e))

        self._repo.guardar(pedido)
        return self._serializar(pedido)

    # ── CU2: Validar pedido ──────────────────────────────────────────────────

    def validar_pedido(self, pedido_id: str, rol: str) -> dict:
        if rol not in _ROLES_VALIDAR:
            raise PermissionError(f"Rol '{rol}' no autorizado para validar pedidos.")

        pedido = self._repo.obtener_por_id(pedido_id)
        if pedido is None:
            raise KeyError(f"Pedido '{pedido_id}' no encontrado.")

        resultado = self._facade.validar_pedido(pedido)  # CREADO → VALIDADO si OK

        if resultado.es_valido:
            pedido.marcar_pendiente_asignacion()  # VALIDADO → PENDIENTE_ASIGNACION
            self._repo.guardar(pedido)

        return {
            "pedido_id": pedido_id,
            "es_valido": resultado.es_valido,
            "errores": resultado.errores,
            "estado": pedido.estado.value,
        }

    # ── Consulta ─────────────────────────────────────────────────────────────

    def obtener_pedido(self, pedido_id: str, rol: str) -> dict:
        if rol not in _ROLES_LEER:
            raise PermissionError(f"Rol '{rol}' no autorizado.")

        pedido = self._repo.obtener_por_id(pedido_id)
        if pedido is None:
            raise KeyError(f"Pedido '{pedido_id}' no encontrado.")

        return self._serializar(pedido)

    # ── Serialización ────────────────────────────────────────────────────────

    def _serializar(self, pedido: Pedido) -> dict:
        return {
            "pedido_id": pedido.pedido_id,
            "canal_origen": pedido.canal_origen.value,
            "estado": pedido.estado.value,
            "origen": {
                "calle": pedido.origen.calle,
                "numero": pedido.origen.numero,
                "ciudad": pedido.origen.ciudad,
                "region": pedido.origen.region,
            },
            "destino": {
                "calle": pedido.destino.calle,
                "numero": pedido.destino.numero,
                "ciudad": pedido.destino.ciudad,
                "region": pedido.destino.region,
            },
            "destinatario": {
                "nombre": pedido.destinatario.nombre,
                "telefono": pedido.destinatario.telefono,
                "email": pedido.destinatario.email,
            },
            "tipo_entrega": pedido.tipo_entrega.value,
            "logistica": {
                "tipo_carga": pedido.logistica.tipo_carga.value,
                "peso_kg": pedido.logistica.peso_kg,
                "volumen_m3": pedido.logistica.volumen_m3,
            },
            "ventana_tiempo": pedido.ventana_tiempo,
            "repartidor_id": pedido.repartidor_id,
            "fecha_creacion": pedido.fecha_creacion.isoformat(),
        }
