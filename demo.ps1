# ===========================================================================
# demo.ps1 - Demostracion en vivo del servicio REST (Entregable 2)
#
# Ejecuta los 4 casos de uso via HTTP con pausas legibles para la audiencia.
# Requiere que el servidor este corriendo: python app.py (en otra terminal).
#
# Uso:  .\demo.ps1                 # modo normal con pausas Enter
#       .\demo.ps1 -Auto           # avanza automaticamente cada 3 s
# ===========================================================================

param([switch]$Auto)

$BASE = "http://localhost:5000"
$ErrorActionPreference = "Stop"

# -- Helpers de presentacion -------------------------------------------------

function Banner($n, $titulo) {
    Write-Host ""
    Write-Host ("=" * 70) -ForegroundColor Cyan
    Write-Host (" PASO $n - $titulo") -ForegroundColor Cyan
    Write-Host ("=" * 70) -ForegroundColor Cyan
}

function Step($texto) {
    Write-Host ""
    Write-Host "  > $texto" -ForegroundColor Yellow
}

function Show($cmd) {
    Write-Host ""
    Write-Host "  $ " -ForegroundColor DarkGray -NoNewline
    Write-Host $cmd -ForegroundColor White
}

function Response($obj, $code) {
    Write-Host ""
    Write-Host "  HTTP $code" -ForegroundColor Green
    ($obj | ConvertTo-Json -Depth 5) -split "`n" | ForEach-Object {
        Write-Host "  $_" -ForegroundColor Gray
    }
}

function ResponseError($code, $msg) {
    Write-Host ""
    Write-Host "  HTTP $code" -ForegroundColor Red
    Write-Host "  $msg" -ForegroundColor Gray
}

function Pause-Demo {
    Write-Host ""
    if ($Auto) {
        Start-Sleep -Seconds 3
    } else {
        Write-Host "  [Enter para continuar]" -ForegroundColor DarkGray -NoNewline
        $null = Read-Host
    }
}

function Invoke-Demo {
    param($Method, $Path, $Role, $Body)
    $headers = @{ "X-User-Role" = $Role }
    $url = "$BASE$Path"
    try {
        if ($Body) {
            $resp = Invoke-WebRequest -Uri $url -Method $Method `
                -Headers $headers -ContentType "application/json" `
                -Body $Body -UseBasicParsing
        } else {
            $resp = Invoke-WebRequest -Uri $url -Method $Method `
                -Headers $headers -UseBasicParsing
        }
        return @{
            code = [int]$resp.StatusCode
            body = $resp.Content | ConvertFrom-Json
        }
    } catch {
        $code = [int]$_.Exception.Response.StatusCode
        # PowerShell 5.1: ErrorDetails.Message contiene el body de error
        $raw = $_.ErrorDetails.Message
        if (-not $raw) {
            try {
                $stream = $_.Exception.Response.GetResponseStream()
                $stream.Position = 0
                $reader = New-Object System.IO.StreamReader($stream)
                $raw = $reader.ReadToEnd()
            } catch { $raw = "" }
        }
        try { $body = $raw | ConvertFrom-Json } catch { $body = @{ error = $raw } }
        return @{ code = $code; body = $body }
    }
}

# -- Verificar que el servidor esta arriba -----------------------------------

Clear-Host
Write-Host ""
Write-Host "  Logistica Ultima Milla - Demostracion E2" -ForegroundColor Cyan
Write-Host "  Servicio REST - 4 Casos de Uso - 9 Endpoints" -ForegroundColor DarkGray
Write-Host ""

try {
    $null = Invoke-WebRequest -Uri "$BASE/repartidores" `
        -Headers @{ "X-User-Role" = "administrador" } `
        -UseBasicParsing -TimeoutSec 10
    Write-Host "  [OK] Servidor disponible en $BASE" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] el servidor no responde en $BASE" -ForegroundColor Red
    Write-Host "    Ejecuta 'python app.py' en otra terminal antes de correr este demo." -ForegroundColor Yellow
    Write-Host "    Detalle: $($_.Exception.Message)" -ForegroundColor DarkGray
    exit 1
}

Pause-Demo

# ===========================================================================
# PASO 1 - Crear repartidor (CRUD admin)
# ===========================================================================

Banner 1 "CRUD de Repartidores (rol administrador)"
Step "Damos de alta un repartidor con capacidad para 3 pedidos."

$bodyRep = '{"repartidor_id":"R001","nombre":"Luis Torres","capacidad_maxima":3}'
Show "POST /repartidores  (X-User-Role: administrador)"
Write-Host "  $bodyRep" -ForegroundColor DarkGray

$r1 = Invoke-Demo POST "/repartidores" "administrador" $bodyRep
Response $r1.body $r1.code

Pause-Demo

# ===========================================================================
# PASO 2 - CU1: Crear pedido
# ===========================================================================

Banner 2 "CU1 - Crear pedido desde canal E-commerce"
Step "El cliente envia un pedido via un portal e-commerce."
Step "El servicio reconstruye la entidad Pedido usando Builder/Director del E1."

$bodyPed = @'
{
  "canal": "ECOMMERCE",
  "origen":  {"calle":"Av. Providencia","numero":"1234","ciudad":"Santiago","region":"RM"},
  "destino": {"calle":"Los Aromos","numero":"567","ciudad":"Valparaiso","region":"V"},
  "destinatario": {"nombre":"Maria Gonzalez","telefono":"+56912345678","email":"maria@mail.com"},
  "tipo_entrega": "NORMAL",
  "logistica": {"tipo_carga":"ESTANDAR","peso_kg":3.5}
}
'@
Show "POST /pedidos  (X-User-Role: operador)"

$r2 = Invoke-Demo POST "/pedidos" "operador" $bodyPed
Response $r2.body $r2.code

$pedidoId = $r2.body.pedido_id
Write-Host ""
Write-Host "  Estado: $($r2.body.estado)" -ForegroundColor Magenta
Write-Host "  pedido_id capturado: $pedidoId" -ForegroundColor Magenta

Pause-Demo

# ===========================================================================
# PASO 3 - CU2: Validar pedido
# ===========================================================================

Banner 3 "CU2 - Validar pedido (ValidacionFacade del E1)"
Step "El Facade ejecuta 4 validadores: Direccion, Destinatario, Logistica, EntregaProgramada."
Step "Si todos pasan: CREADO -> VALIDADO -> PENDIENTE_ASIGNACION."

Show "POST /pedidos/$pedidoId/validar  (X-User-Role: operador)"

$r3 = Invoke-Demo POST "/pedidos/$pedidoId/validar" "operador"
Response $r3.body $r3.code

Write-Host ""
Write-Host "  Estado: $($r3.body.estado)" -ForegroundColor Magenta

Pause-Demo

# ===========================================================================
# PASO 4 - CU3 + CU4: Asignar pedido y notificar
# ===========================================================================

Banner 4 "CU3 - Asignacion automatica (+ CU4 notificacion)"
Step "ServicioAsignacion coordina dos aggregates: Pedido + Repartidor."
Step "Tras asignar, se dispara CU4: notificacion al cliente via EmailAdapter."
Step "(En produccion, CU4 seria una funcion AWS Lambda event-driven.)"

Show "POST /pedidos/$pedidoId/asignar  (X-User-Role: operador)"

$r4 = Invoke-Demo POST "/pedidos/$pedidoId/asignar" "operador"
Response $r4.body $r4.code

Write-Host ""
Write-Host "  Estado: $($r4.body.estado) | Repartidor: $($r4.body.repartidor_nombre)" -ForegroundColor Magenta

Pause-Demo

# ===========================================================================
# PASO 5 - Consultar estado final del pedido
# ===========================================================================

Banner 5 "GET /pedidos/{id} - Consulta del estado final"
Step "El cliente puede consultar el estado en cualquier momento."

Show "GET /pedidos/$pedidoId  (X-User-Role: operador)"

$r5 = Invoke-Demo GET "/pedidos/$pedidoId" "operador"
Response $r5.body $r5.code

Pause-Demo

# ===========================================================================
# PASO 6 - Errores de negocio (codigos HTTP semanticos)
# ===========================================================================

Banner 6 "Manejo de errores de negocio"
Step "Mostramos 2 escenarios de error con codigos HTTP semanticos."

# 403 Forbidden
Step "(a) Rol 'repartidor' intenta crear otro repartidor (debe fallar con 403)."
Show "POST /repartidores  (X-User-Role: repartidor)"
$r6a = Invoke-Demo POST "/repartidores" "repartidor" '{"repartidor_id":"X","nombre":"X","capacidad_maxima":1}'
ResponseError $r6a.code $r6a.body.error

# 404 Not Found
Step "(b) Consultar pedido inexistente (debe fallar con 404)."
Show "GET /pedidos/no-existe  (X-User-Role: operador)"
$r6b = Invoke-Demo GET "/pedidos/no-existe" "operador"
ResponseError $r6b.code $r6b.body.error

Pause-Demo

# ===========================================================================
# CIERRE
# ===========================================================================

Write-Host ""
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host "  Demo completada." -ForegroundColor Cyan
Write-Host ("=" * 70) -ForegroundColor Cyan
Write-Host ""
Write-Host "  Resumen de los 4 CU demostrados:" -ForegroundColor White
Write-Host "    CU1  POST /pedidos                       -> 201 CREADO" -ForegroundColor Gray
Write-Host "    CU2  POST /pedidos/<id>/validar          -> 200 PENDIENTE_ASIGNACION" -ForegroundColor Gray
Write-Host "    CU3  POST /pedidos/<id>/asignar          -> 200 ASIGNADO" -ForegroundColor Gray
Write-Host "    CU4  Notificacion automatica via Email   -> EmailAdapter (LSP)" -ForegroundColor Gray
Write-Host ""
Write-Host "  Codigos HTTP semanticos: 201, 200, 400, 403, 404, 409" -ForegroundColor Gray
Write-Host "  Errores: JSON legible, nunca stack traces Python." -ForegroundColor Gray
Write-Host ""
