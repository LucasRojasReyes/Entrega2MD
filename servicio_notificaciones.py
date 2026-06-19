import threading
import time
from flask import Flask, jsonify, request

from infraestructura.cola_notificaciones import cola_global
from dominio.notificaciones.email_adapter import EmailAdapter

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = '*'
    response.headers['Access-Control-Allow-Methods'] = '*'
    return response

notificador = EmailAdapter()
historial_procesados = []

def worker_notificaciones():
    """Hilo consumidor en background."""
    print("[Worker] Iniciando consumidor de notificaciones...")
    while True:
        msg = cola_global.consumir(timeout=2)
        if msg:
            time.sleep(1.5)  # Simular latencia de red para que sea visible en el dashboard
            if msg.evento == "PEDIDO_ASIGNADO":
                payload = msg.payload
                email_cliente = payload.get("email_cliente")
                pedido_id = payload.get("pedido_id")
                estado = payload.get("estado")
                
                asunto = f"Actualización de su pedido {pedido_id}"
                cuerpo = f"Su pedido ahora está en estado: {estado}."
                
                if email_cliente:
                    try:
                        exito = notificador.enviar(email_cliente, asunto, cuerpo)
                        if not exito:
                            raise Exception("Fallo al enviar correo")
                        print(f"[Worker] Notificación procesada con éxito para {pedido_id}")
                        historial_procesados.insert(0, f"[{time.strftime('%H:%M:%S')}] Email enviado a: {email_cliente} (Pedido: {pedido_id})")
                    except Exception as e:
                        print(f"[Worker] Error procesando notificación: {e}. Reintentando...")
                        cola_global.reintentar_o_dlq(msg)
                else:
                    print(f"[Worker] Mensaje sin email_cliente para {pedido_id}, descartando o enviando a DLQ.")
                    cola_global.reintentar_o_dlq(msg)
            else:
                print(f"[Worker] Evento desconocido: {msg.evento}")
                cola_global.reintentar_o_dlq(msg)

@app.get("/")
def health_check():
    return jsonify({
        "servicio": "Servicio de Notificaciones",
        "estado_cola": cola_global.estado(),
        "ultimos_procesados": historial_procesados[:5]
    })

@app.get("/dlq")
def get_dlq():
    estado = cola_global.estado()
    return jsonify({
        "dlq_mensajes": estado.get("dlq_mensajes", [])
    })

@app.post("/notificar")
def notificar_evento():
    data = request.get_json(silent=True)
    if not data or "evento" not in data or "payload" not in data:
        return jsonify({"error": "Formato inválido. Se requiere 'evento' y 'payload'."}), 400
    
    evento = data["evento"]
    payload = data["payload"]
    
    # Publicar en la cola en memoria de ESTE proceso
    cola_global.publicar(evento, payload)
    
    return jsonify({"mensaje": f"Evento {evento} encolado para procesamiento."}), 202

if __name__ == "__main__":
    # Iniciar hilo consumidor
    t = threading.Thread(target=worker_notificaciones, daemon=True)
    t.start()
    
    # Iniciar Flask en puerto 5001
    app.run(debug=False, host="0.0.0.0", port=5001)
