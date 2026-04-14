"""
MÓDULO: Pagos
=============
Alta cohesión: solo gestiona pagos.
Se comunica con otros módulos ÚNICAMENTE a través de interfaces/contratos.
No importa módulos de usuarios ni pedidos directamente.
"""

import uuid
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Pago:
    pedido_id: str
    monto: float
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    estado: str = "pendiente"   # pendiente | aprobado | rechazado
    procesado_en: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


class PagoRepositorio:
    """Capa de acceso a datos para pagos."""

    def __init__(self):
        self._store: dict[str, Pago] = {}

    def guardar(self, pago: Pago) -> None:
        self._store[pago.id] = pago

    def buscar_por_pedido(self, pedido_id: str) -> list[Pago]:
        return [p for p in self._store.values() if p.pedido_id == pedido_id]

    def todos(self) -> list[Pago]:
        return list(self._store.values())


class PagoServicio:
    """
    Lógica de negocio de pagos.
    Recibe datos planos (monto, pedido_id) — NO importa otros módulos.
    """

    LIMITE_APROBACION = 1000.0

    def __init__(self, repositorio: PagoRepositorio):
        self.repo = repositorio

    def procesar(self, pedido_id: str, monto: float) -> tuple[bool, str, Optional[str]]:
        if monto <= 0:
            return False, "El monto debe ser mayor a cero.", None

        pago = Pago(pedido_id=pedido_id, monto=monto)
        aprobado = monto <= self.LIMITE_APROBACION
        pago.estado = "aprobado" if aprobado else "rechazado"
        self.repo.guardar(pago)

        if aprobado:
            return True, f"Pago {pago.id} aprobado por ${monto:.2f}.", pago.id
        else:
            return False, f"Pago rechazado: monto ${monto:.2f} supera límite.", pago.id

    def historial(self, pedido_id: str = None) -> list[dict]:
        pagos = self.repo.buscar_por_pedido(pedido_id) if pedido_id else self.repo.todos()
        return [p.to_dict() for p in pagos]


class PagoControlador:
    """Punto de entrada (interfaz pública del módulo)."""

    def __init__(self):
        repo = PagoRepositorio()
        self.servicio = PagoServicio(repo)

    def procesar_pago(self, pedido_id: str, monto: float) -> dict:
        ok, mensaje, pago_id = self.servicio.procesar(pedido_id, monto)
        return {"ok": ok, "mensaje": mensaje, "pago_id": pago_id}

    def historial_pagos(self, pedido_id: str = None) -> list[dict]:
        return self.servicio.historial(pedido_id)
