from typing import Dict, List, Optional
import json
import sqlite3
from datetime import datetime

from dominio.pedidos.value_objects import (
    IRepositorioPedidos, CanalOrigen, Direccion,
    Destinatario, InfoLogistica, TipoCarga, TipoEntrega
)
from dominio.pedidos.estado_pedido import EstadoPedido
from dominio.pedidos.pedido import Pedido

DB_PATH = "pedidos.db"


class PedidoRepositoryMemoria(IRepositorioPedidos):
    """
    Patrón Repository — implementación en memoria.
    La lógica de negocio no sabe si los datos vienen de memoria, BD o API.
    Vincula Mantenibilidad: cambiar a BD real = reemplazar solo esta clase.
    Vincula Rendimiento: sin I/O externo garantiza latencia < 200ms.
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


class PedidoRepositorySQLite(IRepositorioPedidos):
    """
    Repository con persistencia real en SQLite y misma interfaz que PedidoRepositoryMemoria.
    
    Repartidores se mantienen en memoria (RepartidorRepositoryMemoria)
    porque toleran consistencia eventual, su estado es operacional
    y recuperable por un administrador si el proceso reinicia.
    """

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS pedidos (
                    pedido_id TEXT PRIMARY KEY,
                    datos     TEXT NOT NULL
                )
            """)
            conn.commit()

    def guardar(self, pedido) -> None:
        datos = {
            "pedido_id":         pedido.pedido_id,
            "canal_origen":      pedido.canal_origen.value,
            "origen": {
                "calle":  pedido.origen.calle,
                "numero": pedido.origen.numero,
                "ciudad": pedido.origen.ciudad,
                "region": pedido.origen.region,
            },
            "destino": {
                "calle":  pedido.destino.calle,
                "numero": pedido.destino.numero,
                "ciudad": pedido.destino.ciudad,
                "region": pedido.destino.region,
            },
            "destinatario": {
                "nombre":   pedido.destinatario.nombre,
                "telefono": pedido.destinatario.telefono,
                "email":    pedido.destinatario.email,
            },
            "tipo_entrega": pedido.tipo_entrega.value,
            "logistica": {
                "tipo_carga": pedido.logistica.tipo_carga.value,
                "peso_kg":    pedido.logistica.peso_kg,
                "volumen_m3": pedido.logistica.volumen_m3,
            },
            "ventana_tiempo":    str(pedido.ventana_tiempo) if pedido.ventana_tiempo else None,
            "estado":            pedido.estado.value,
            "repartidor_id":     pedido.repartidor_id,
            "historial_eventos": pedido.historial_eventos,
            "fecha_creacion":    str(pedido.fecha_creacion),
        }
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO pedidos (pedido_id, datos) VALUES (?, ?)",
                (pedido.pedido_id, json.dumps(datos))
            )
            conn.commit()

    def obtener_por_id(self, pedido_id: str) -> Optional[object]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT datos FROM pedidos WHERE pedido_id = ?",
                (pedido_id,)
            ).fetchone()
        if not row:
            return None
        return self._reconstruir_pedido(json.loads(row[0]))

    def listar_pendientes(self) -> List:
        todos = self.listar_todos()
        return [p for p in todos if p.estado == EstadoPedido.PENDIENTE_ASIGNACION]

    def listar_todos(self) -> List:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("SELECT datos FROM pedidos").fetchall()
        return [self._reconstruir_pedido(json.loads(row[0])) for row in rows]

    def obtener_todos(self) -> List:
        return self.listar_todos()

    def _reconstruir_pedido(self, datos: dict) -> Pedido:
        pedido = Pedido.__new__(Pedido)

        pedido.pedido_id    = datos["pedido_id"]
        pedido.canal_origen = CanalOrigen(datos["canal_origen"])

        o = datos["origen"]
        pedido.origen = Direccion(
            calle=o["calle"], numero=o["numero"],
            ciudad=o["ciudad"], region=o["region"]
        )

        d = datos["destino"]
        pedido.destino = Direccion(
            calle=d["calle"], numero=d["numero"],
            ciudad=d["ciudad"], region=d["region"]
        )

        dest = datos["destinatario"]
        pedido.destinatario = Destinatario(
            nombre=dest["nombre"],
            telefono=dest["telefono"],
            email=dest.get("email")
        )

        pedido.tipo_entrega = TipoEntrega(datos["tipo_entrega"])

        log = datos["logistica"]
        pedido.logistica = InfoLogistica(
            tipo_carga=TipoCarga(log["tipo_carga"]),
            peso_kg=log["peso_kg"],
            volumen_m3=log.get("volumen_m3")
        )

        pedido.ventana_tiempo    = datos.get("ventana_tiempo")
        pedido.estado            = EstadoPedido(datos["estado"])
        pedido.repartidor_id     = datos.get("repartidor_id")
        pedido.historial_eventos = datos.get("historial_eventos", [])

        try:
            pedido.fecha_creacion = datetime.fromisoformat(datos["fecha_creacion"])
        except Exception:
            pedido.fecha_creacion = datetime.now()

        return pedido