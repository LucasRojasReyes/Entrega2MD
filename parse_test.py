import json
import re
from datetime import datetime
from dominio.pedidos.value_objects import CanalOrigen, Direccion, Destinatario, InfoLogistica, TipoCarga, TipoEntrega
from dominio.pedidos.estado_pedido import EstadoPedido
from dominio.pedidos.pedido import Pedido

def _reconstruir_pedido(datos: dict) -> Pedido:
    pedido = Pedido.__new__(Pedido)
    pedido.pedido_id = datos["pedido_id"]
    canal_str = datos["canal_origen"].split(".")[-1]
    pedido.canal_origen = CanalOrigen[canal_str]

    def parse_direccion(d_str):
        parts = d_str.split(", ")
        region = parts[-1] if len(parts) > 1 else ""
        ciudad = parts[1] if len(parts) > 2 else ""
        calle_num = parts[0]
        num = calle_num.split(" ")[-1] if " " in calle_num else ""
        calle = calle_num.rsplit(" ", 1)[0] if " " in calle_num else calle_num
        return Direccion(calle=calle, numero=num, ciudad=ciudad, region=region)
    pedido.origen = parse_direccion(datos["origen"])
    pedido.destino = parse_direccion(datos["destino"])

    def parse_destinatario(d_str):
        m = re.search(r"nombre='([^']*)', telefono='([^']*)', email=([^)]*)", d_str)
        if m:
            email = m.group(3) if m.group(3) != 'None' else None
            email = email.strip("'") if email else None
            return Destinatario(nombre=m.group(1), telefono=m.group(2), email=email)
        return Destinatario("Mock", "000")
    pedido.destinatario = parse_destinatario(datos["destinatario"])

    tipo_e_str = datos["tipo_entrega"].split(".")[-1]
    pedido.tipo_entrega = TipoEntrega[tipo_e_str]

    def parse_logistica(l_str):
        tc_m = re.search(r"tipo_carga=.*?\.([^:]+):", l_str)
        tc_str = tc_m.group(1) if tc_m else "ESTANDAR"
        p_m = re.search(r"peso_kg=([^,]+)", l_str)
        peso = float(p_m.group(1)) if p_m else 1.0
        v_m = re.search(r"volumen_m3=([^)]+)", l_str)
        vol = float(v_m.group(1)) if v_m and v_m.group(1) != 'None' else None
        return InfoLogistica(tipo_carga=TipoCarga[tc_str], peso_kg=peso, volumen_m3=vol)
    pedido.logistica = parse_logistica(datos["logistica"])
    pedido.ventana_tiempo = datos["ventana_tiempo"]
    estado_str = datos["estado"].split(".")[-1]
    pedido.estado = EstadoPedido[estado_str]
    pedido.repartidor_id = datos["repartidor_id"]
    pedido.historial_eventos = datos["historial_eventos"]
    try:
        pedido.fecha_creacion = datetime.fromisoformat(datos["fecha_creacion"].replace(" ", "T"))
    except:
        pedido.fecha_creacion = datetime.now()
    return pedido

datos = {"pedido_id": "b6d77ea6-1faa-4496-9ae3-fd6b2f5d60c9", "canal_origen": "CanalOrigen.ECOMMERCE", "origen": "A 1, B, C", "destino": "D 2, E, F", "destinatario": "Destinatario(nombre='N', telefono='123', email=None)", "tipo_entrega": "TipoEntrega.NORMAL", "logistica": "InfoLogistica(tipo_carga=<TipoCarga.ESTANDAR: 'ESTANDAR'>, peso_kg=10.0, volumen_m3=None)", "ventana_tiempo": None, "estado": "EstadoPedido.CREADO", "repartidor_id": None, "historial_eventos": [{"timestamp": "2026-06-17T23:10:20.057254", "descripcion": "Pedido creado desde canal: ECOMMERCE", "estado": "CREADO"}], "fecha_creacion": "2026-06-17 23:10:20.057249"}
p = _reconstruir_pedido(datos)
print(p.estado)
print(p.origen)
