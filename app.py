"""
app.py — Entry point del servicio REST.

ÚNICO lugar donde se instancian repositorios y servicios (inyección de dependencias).
Regla de dependencias:
  presentacion/ → aplicacion/ → dominio/ + infraestructura/
  dominio/ NO importa desde infraestructura/ ni presentacion/
"""
from flask import Flask, jsonify

# Infraestructura
from infraestructura.pedido_repository import PedidoRepositoryMemoria
from infraestructura.repartidor_repository import RepartidorRepositoryMemoria

# Dominio
from dominio.pedidos.validacion_facade import ValidacionFacade
from dominio.operaciones.servicio_asignacion import ServicioAsignacion
from dominio.notificaciones.email_adapter import EmailAdapter

# Aplicación
from aplicacion.pedido_service import PedidoService
from aplicacion.operaciones_service import OperacionesService
from aplicacion.notificacion_service import NotificacionService
from aplicacion.crud_service import CrudRepartidorService

# Presentación
from presentacion.pedido_controller import pedido_bp, init_pedido_controller
from presentacion.operaciones_controller import operaciones_bp, init_operaciones_controller


def create_app() -> Flask:
    app = Flask(__name__)

    # ── Infraestructura: repositorios en memoria ─────────────────────────────
    repo_pedidos = PedidoRepositoryMemoria()
    repo_repartidores = RepartidorRepositoryMemoria()

    # ── Dominio: objetos sin estado de infraestructura ───────────────────────
    facade = ValidacionFacade()
    servicio_asignacion = ServicioAsignacion(repo_pedidos, repo_repartidores)

    # ── Notificador: EmailAdapter por defecto (intercambiable por SMSAdapter) ─
    notificador = EmailAdapter()

    # ── Servicios de aplicación (Service Layer) ───────────────────────────────
    pedido_service = PedidoService(repo_pedidos, facade)
    operaciones_service = OperacionesService(servicio_asignacion, repo_pedidos)
    notificacion_service = NotificacionService(notificador)
    crud_service = CrudRepartidorService(repo_repartidores)

    # ── Wiring: inyectar services en controllers ──────────────────────────────
    init_pedido_controller(pedido_service, operaciones_service, notificacion_service)
    init_operaciones_controller(crud_service)

    # ── Registro de blueprints ────────────────────────────────────────────────
    app.register_blueprint(pedido_bp)
    app.register_blueprint(operaciones_bp)

    # ── Endpoint meta (health check + documentación de rutas) ────────────────
    # No expone lógica de negocio. Útil para verificar en navegador que el
    # servicio está vivo y conocer los endpoints disponibles.
    @app.get("/")
    def index():
        rutas = []
        for rule in app.url_map.iter_rules():
            if rule.endpoint in ("static", "index"):
                continue
            metodos = sorted(rule.methods - {"HEAD", "OPTIONS"})
            for m in metodos:
                rutas.append(f"{m:<6} {rule.rule}")
        return jsonify({
            "servicio": "Logística Última Milla — Entregable 2",
            "estado": "OK",
            "version": "1.0",
            "endpoints": sorted(rutas),
            "autenticacion": {
                "header": "X-User-Role",
                "roles_validos": ["operador", "administrador", "repartidor", "externo"],
            },
            "demo": "Ejecutar:  powershell -ExecutionPolicy Bypass -File .\\demo.ps1",
        })

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
