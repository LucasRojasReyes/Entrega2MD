# Módulo interno — CU4 no se expone como endpoint público.
# La notificación es event-driven: se dispara desde pedido_controller.py
# tras una asignación exitosa (POST /pedidos/<id>/asignar).
#
# Candidato a serverless (AWS Lambda triggered por cambio de estado):
#   - Stateless: no mantiene estado entre invocaciones.
#   - Asíncrono: el cliente ya recibió su 201/200 cuando se dispara.
#   - INotificador desacopla el dominio del proveedor cloud → mitiga vendor lock-in.
