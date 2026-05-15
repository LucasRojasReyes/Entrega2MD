from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

from dominio.pedidos.pedido import Pedido
from dominio.pedidos.value_objects import TipoEntrega


@dataclass
class ResultadoValidacion:
    es_valido: bool
    errores: List[str] = field(default_factory=list)

    def agregar_error(self, mensaje: str) -> None:
        self.errores.append(mensaje)
        self.es_valido = False


class IValidador(ABC):
    @abstractmethod
    def validar(self, pedido: Pedido, resultado: ResultadoValidacion) -> None: ...


class ValidadorDireccion(IValidador):
    def validar(self, pedido: Pedido, resultado: ResultadoValidacion) -> None:
        if not pedido.origen.es_interpretable():
            resultado.agregar_error("La dirección de origen no es interpretable.")
        if not pedido.destino.es_interpretable():
            resultado.agregar_error("La dirección de destino no es interpretable.")


class ValidadorDestinatario(IValidador):
    def validar(self, pedido: Pedido, resultado: ResultadoValidacion) -> None:
        if not pedido.destinatario.nombre.strip():
            resultado.agregar_error("El nombre del destinatario está vacío.")
        if not pedido.destinatario.telefono.strip():
            resultado.agregar_error("El medio de contacto del destinatario está vacío.")


class ValidadorLogistica(IValidador):
    MAX_PESO_KG = 500.0

    def validar(self, pedido: Pedido, resultado: ResultadoValidacion) -> None:
        if pedido.logistica.peso_kg > self.MAX_PESO_KG:
            resultado.agregar_error(
                f"Peso {pedido.logistica.peso_kg}kg supera el máximo de {self.MAX_PESO_KG}kg."
            )


class ValidadorEntregaProgramada(IValidador):
    def validar(self, pedido: Pedido, resultado: ResultadoValidacion) -> None:
        if pedido.tipo_entrega == TipoEntrega.PROGRAMADA and not pedido.ventana_tiempo:
            resultado.agregar_error(
                "Los pedidos con entrega PROGRAMADA requieren ventana de tiempo."
            )


class ValidacionFacade:
    """Facade del E1 — reutilizado sin modificar su lógica de negocio."""

    def __init__(self):
        self._validadores: List[IValidador] = [
            ValidadorDireccion(),
            ValidadorDestinatario(),
            ValidadorLogistica(),
            ValidadorEntregaProgramada(),
        ]

    def validar_pedido(self, pedido: Pedido) -> ResultadoValidacion:
        resultado = ResultadoValidacion(es_valido=True)
        for validador in self._validadores:
            validador.validar(pedido, resultado)
        if resultado.es_valido:
            pedido.validar()  # CREADO → VALIDADO
        return resultado

    def registrar_validador(self, validador: IValidador) -> None:
        self._validadores.append(validador)
