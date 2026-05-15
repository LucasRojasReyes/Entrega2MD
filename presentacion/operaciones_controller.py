from flask import Blueprint, request, jsonify

operaciones_bp = Blueprint("operaciones", __name__)

_crud_service = None


def init_operaciones_controller(crud_service):
    global _crud_service
    _crud_service = crud_service


def _rol() -> str:
    return request.headers.get("X-User-Role", "externo")


# ── CRUD Repartidores ────────────────────────────────────────────────────────

@operaciones_bp.post("/repartidores")
def crear_repartidor():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido."}), 400
    try:
        resultado = _crud_service.crear(data, _rol())
        return jsonify(resultado), 201
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400


@operaciones_bp.get("/repartidores")
def listar_repartidores():
    try:
        resultado = _crud_service.listar(_rol())
        return jsonify(resultado), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403


@operaciones_bp.get("/repartidores/<repartidor_id>")
def obtener_repartidor(repartidor_id):
    try:
        resultado = _crud_service.obtener(repartidor_id, _rol())
        return jsonify(resultado), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except KeyError as e:
        return jsonify({"error": str(e)}), 404


@operaciones_bp.put("/repartidores/<repartidor_id>")
def actualizar_repartidor(repartidor_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido."}), 400
    try:
        resultado = _crud_service.actualizar(repartidor_id, data, _rol())
        return jsonify(resultado), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except KeyError as e:
        return jsonify({"error": str(e)}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@operaciones_bp.delete("/repartidores/<repartidor_id>")
def eliminar_repartidor(repartidor_id):
    try:
        _crud_service.eliminar(repartidor_id, _rol())
        return jsonify({"mensaje": f"Repartidor '{repartidor_id}' eliminado correctamente."}), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except KeyError as e:
        return jsonify({"error": str(e)}), 404
