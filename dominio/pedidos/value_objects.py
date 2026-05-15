from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TipoEntrega(Enum):
    NORMAL = "NORMAL"
    EXPRESS = "EXPRESS"
    PROGRAMADA = "PROGRAMADA"


class TipoCarga(Enum):
    FRAGIL = "FRAGIL"
    ESTANDAR = "ESTANDAR"
    REFRIGERADO = "REFRIGERADO"
    SOBREDIMENSIONADO = "SOBREDIMENSIONADO"


class CanalOrigen(Enum):
    ECOMMERCE = "ECOMMERCE"
    TIENDA_FISICA = "TIENDA_FISICA"
    API_EXTERNA = "API_EXTERNA"
    TELEFONO = "TELEFONO"


@dataclass(frozen=True)
class Direccion:
    calle: str
    numero: str
    ciudad: str
    region: str

    def __post_init__(self):
        if not self.calle or not self.ciudad:
            raise ValueError("Dirección inválida: calle y ciudad son obligatorias.")

    def es_interpretable(self) -> bool:
        return bool(self.calle.strip() and self.numero.strip() and self.ciudad.strip())

    def __str__(self) -> str:
        return f"{self.calle} {self.numero}, {self.ciudad}, {self.region}"


@dataclass(frozen=True)
class Destinatario:
    nombre: str
    telefono: str
    email: Optional[str] = None

    def __post_init__(self):
        if not self.nombre or not self.telefono:
            raise ValueError("Destinatario inválido: nombre y teléfono son obligatorios.")


@dataclass(frozen=True)
class InfoLogistica:
    tipo_carga: TipoCarga
    peso_kg: float
    volumen_m3: Optional[float] = None

    def __post_init__(self):
        if self.peso_kg <= 0:
            raise ValueError("El peso debe ser positivo.")


# Interfaces DIP — el dominio declara qué necesita; infraestructura define cómo.

class IRepositorioPedidos(ABC):
    @abstractmethod
    def guardar(self, pedido) -> None: ...

    @abstractmethod
    def obtener_por_id(self, pedido_id: str): ...

    @abstractmethod
    def listar_pendientes(self) -> list: ...

    @abstractmethod
    def listar_todos(self) -> list: ...


class IRepositorioRepartidores(ABC):
    @abstractmethod
    def guardar(self, repartidor) -> None: ...

    @abstractmethod
    def obtener_disponibles(self) -> list: ...

    @abstractmethod
    def obtener_por_id(self, repartidor_id: str): ...

    @abstractmethod
    def listar_todos(self) -> list: ...

    @abstractmethod
    def eliminar(self, repartidor_id: str) -> bool: ...
