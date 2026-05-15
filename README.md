# Logística Última Milla — Servicio REST (Entregable 2)

Servicio web REST para la empresa de logística de última milla del Entregable 1.  
Arquitectura en capas + Cliente-Servidor · Flask · Python 3.10+

> **Base del proyecto (Entregable 1):** [github.com/LucasRojasReyes/Entrega1MD](https://github.com/LucasRojasReyes/Entrega1MD)
> Este repositorio expone como servicio REST los 4 casos de uso modelados con DDD en el E1. La lógica de dominio (Builder, ValidacionFacade, ServicioAsignacion, Adapters) fue portada sin modificar; lo que cambia en el E2 es la arquitectura que la envuelve.

---

## Requisitos

- Python 3.10 o superior
- pip

## Instalación y ejecución

```bash
# 1. Clonar el repositorio y entrar a la carpeta del proyecto
git clone https://github.com/LucasRojasReyes/Entrega2MD.git
cd Entrega2MD

# 2. (Opcional) Crear entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Levantar el servicio
python app.py
```

El servidor queda disponible en `http://localhost:5000`.

---

## Autenticación (simulada)

Todos los endpoints leen el header `X-User-Role`.  
Valores válidos: `operador`, `administrador`, `repartidor`, `externo`.

```
X-User-Role: administrador
```

---

## Endpoints

### CU1 — Crear pedido
```
POST /pedidos
X-User-Role: operador
Content-Type: application/json

{
  "canal": "ECOMMERCE",
  "origen": {"calle": "Av. Providencia", "numero": "1234", "ciudad": "Santiago", "region": "RM"},
  "destino": {"calle": "Los Aromos", "numero": "567", "ciudad": "Valparaíso", "region": "V"},
  "destinatario": {"nombre": "María González", "telefono": "+56912345678", "email": "maria@mail.com"},
  "tipo_entrega": "NORMAL",
  "logistica": {"tipo_carga": "ESTANDAR", "peso_kg": 3.5}
}
```
Respuesta: `201` con el pedido creado · `400` si datos inválidos · `403` si rol no autorizado

---

### CU2 — Validar pedido
```
POST /pedidos/<pedido_id>/validar
X-User-Role: operador
```
Respuesta: `200` con `es_valido: true` · `400` con lista de errores si falla validación · `404` si no existe

---

### CU3 — Asignar pedido (+ CU4 notificación automática)
```
POST /pedidos/<pedido_id>/asignar
X-User-Role: operador
```
Tras una asignación exitosa, CU4 notifica automáticamente al cliente por email.  
Respuesta: `200` asignado · `409` sin repartidor disponible · `404` pedido no encontrado

---

### Consultar pedido
```
GET /pedidos/<pedido_id>
X-User-Role: operador
```
Respuesta: `200` con estado actual · `404` si no existe

---

### CRUD Repartidores (solo rol `administrador`)

```
POST   /repartidores                    # Crear
GET    /repartidores                    # Listar todos
GET    /repartidores/<repartidor_id>    # Obtener uno
PUT    /repartidores/<repartidor_id>    # Actualizar
DELETE /repartidores/<repartidor_id>    # Eliminar
```

Ejemplo — crear repartidor:
```json
{
  "repartidor_id": "R001",
  "nombre": "Luis Torres",
  "capacidad_maxima": 3
}
```

---

## Flujo completo de prueba (curl)

```bash
# 1. Crear repartidor
curl -s -X POST http://localhost:5000/repartidores \
  -H "Content-Type: application/json" \
  -H "X-User-Role: administrador" \
  -d '{"repartidor_id":"R001","nombre":"Luis Torres","capacidad_maxima":3}'

# 2. Crear pedido (CU1)
curl -s -X POST http://localhost:5000/pedidos \
  -H "Content-Type: application/json" \
  -H "X-User-Role: operador" \
  -d '{
    "canal":"ECOMMERCE",
    "origen":{"calle":"Av. Providencia","numero":"1234","ciudad":"Santiago","region":"RM"},
    "destino":{"calle":"Los Aromos","numero":"567","ciudad":"Valparaiso","region":"V"},
    "destinatario":{"nombre":"Maria Gonzalez","telefono":"+56912345678","email":"maria@mail.com"},
    "tipo_entrega":"NORMAL",
    "logistica":{"tipo_carga":"ESTANDAR","peso_kg":3.5}
  }'

# 3. Validar pedido (CU2) — reemplazar <ID> con el pedido_id del paso anterior
curl -s -X POST http://localhost:5000/pedidos/<ID>/validar \
  -H "X-User-Role: operador"

# 4. Asignar pedido (CU3) — dispara CU4 automáticamente
curl -s -X POST http://localhost:5000/pedidos/<ID>/asignar \
  -H "X-User-Role: operador"

# 5. Consultar estado final
curl -s http://localhost:5000/pedidos/<ID> \
  -H "X-User-Role: operador"
```

---

## Estructura del proyecto

```
logistica_ultima_milla/
├── presentacion/          # Capa Presentación — MVC Controllers (Flask Blueprints)
├── aplicacion/            # Capa Aplicación — Service Layer (CU1–CU4 + CRUD)
├── dominio/               # Capa Dominio — módulos por Bounded Context
│   ├── pedidos/           # Aggregate Root Pedido, ValidacionFacade, Value Objects
│   ├── operaciones/       # Repartidor, ServicioAsignacion
│   └── notificaciones/    # INotificador, EmailAdapter, SMSAdapter
├── infraestructura/       # Patrón Repository — dict en memoria
├── app.py                 # Entry point — ensamble de dependencias y rutas
└── requirements.txt
```

---

## Errores

Todos los errores retornan JSON con el formato:
```json
{"error": "mensaje legible"}
```
Nunca se exponen stack traces de Python.
