import re
from dominio.pedidos.value_objects import CanalOrigen, Direccion, Destinatario, InfoLogistica, TipoCarga, TipoEntrega
from dominio.pedidos.estado_pedido import EstadoPedido

def parse_direccion(d_str):
    parts = d_str.split(", ")
    region = parts[-1] if len(parts) > 1 else ""
    ciudad = parts[1] if len(parts) > 2 else ""
    calle_num = parts[0]
    num = calle_num.split(" ")[-1] if " " in calle_num else ""
    calle = calle_num.rsplit(" ", 1)[0] if " " in calle_num else calle_num
    return Direccion(calle=calle, numero=num, ciudad=ciudad, region=region)

def parse_destinatario(d_str):
    m = re.search(r"nombre='([^']*)', telefono='([^']*)', email=([^)]*)", d_str)
    if m:
        email = m.group(3) if m.group(3) != 'None' else None
        email = email.strip("'") if email else None
        return Destinatario(nombre=m.group(1), telefono=m.group(2), email=email)
    return Destinatario("Mock", "000")

def parse_logistica(l_str):
    tc_m = re.search(r"tipo_carga=.*?\.([^:]+):", l_str)
    tc_str = tc_m.group(1) if tc_m else "ESTANDAR"
    p_m = re.search(r"peso_kg=([^,]+)", l_str)
    peso = float(p_m.group(1)) if p_m else 1.0
    v_m = re.search(r"volumen_m3=([^)]+)", l_str)
    vol = float(v_m.group(1)) if v_m and v_m.group(1) != 'None' else None
    return InfoLogistica(tipo_carga=TipoCarga[tc_str], peso_kg=peso, volumen_m3=vol)

d = "A 1, B, C"
print(parse_direccion(d))
dest = "Destinatario(nombre='N', telefono='123', email=None)"
print(parse_destinatario(dest))
log = "InfoLogistica(tipo_carga=<TipoCarga.ESTANDAR: 'ESTANDAR'>, peso_kg=10.0, volumen_m3=None)"
print(parse_logistica(log))
