from flask import Blueprint, request, jsonify

pedido_bp = Blueprint("pedidos", __name__)

# Referencias a services — inyectadas desde app.py (único punto de ensamble)
_pedido_service = None
_operaciones_service = None
_notificacion_service = None


def init_pedido_controller(pedido_service, operaciones_service, notificacion_service):
    global _pedido_service, _operaciones_service, _notificacion_service
    _pedido_service = pedido_service
    _operaciones_service = operaciones_service
    _notificacion_service = notificacion_service


def _rol() -> str:
    """Extrae el rol del header X-User-Role. Vincula A3 (Seguridad)."""
    return request.headers.get("X-User-Role", "externo")


# ── CU1: Crear pedido ────────────────────────────────────────────────────────

@pedido_bp.post("/pedidos")
def crear_pedido():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido."}), 400
    try:
        resultado = _pedido_service.crear_pedido(data, _rol())
        return jsonify(resultado), 201
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400


# ── CU2: Validar pedido ──────────────────────────────────────────────────────

@pedido_bp.post("/pedidos/<pedido_id>/validar")
def validar_pedido(pedido_id):
    try:
        resultado = _pedido_service.validar_pedido(pedido_id, _rol())
        if not resultado["es_valido"]:
            return jsonify(resultado), 400
        return jsonify(resultado), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except KeyError as e:
        return jsonify({"error": str(e)}), 404


# ── CU3: Asignar pedido (+ CU4 notificación automática) ─────────────────────

@pedido_bp.post("/pedidos/<pedido_id>/asignar")
def asignar_pedido(pedido_id):
    try:
        resultado = _operaciones_service.asignar_automatico(pedido_id, _rol())
        if not resultado["asignado"]:
            return jsonify(resultado), 409

        # CU4: notificar al cliente tras la asignación (event-driven, asíncrono)
        pedido_data = _pedido_service.obtener_pedido(pedido_id, "administrador")
        contacto = (
            pedido_data["destinatario"].get("email")
            or pedido_data["destinatario"]["telefono"]
        )
        _notificacion_service.notificar_cliente(pedido_id, contacto, resultado["estado"])

        return jsonify(resultado), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except KeyError as e:
        return jsonify({"error": str(e)}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# ── Consulta de estado ───────────────────────────────────────────────────────

@pedido_bp.get("/pedidos/<pedido_id>")
def obtener_pedido(pedido_id):
    try:
        resultado = _pedido_service.obtener_pedido(pedido_id, _rol())
        return jsonify(resultado), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except KeyError as e:
        return jsonify({"error": str(e)}), 404
