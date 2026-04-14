"""
MÓDULO: Pedidos
===============
Alta cohesión: solo gestiona pedidos.
Se comunica con usuarios y pagos a través de sus interfaces públicas,
NO accediendo directamente a sus datos internos.
"""

import uuid
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional, Protocol


# ─────────────────────────────────────────
# PROTOCOLOS (contratos / interfaces)
# Desacoplan Pedidos de implementaciones concretas
# ─────────────────────────────────────────

class IUsuarioServicio(Protocol):
    """Contrato mínimo que Pedidos necesita de Usuarios."""
    def usuario_valido(self, uid: str) -> bool: ...


class IPagoServicio(Protocol):
    """Contrato mínimo que Pedidos necesita de Pagos."""
    def procesar_pago(self, pedido_id: str, monto: float) -> dict: ...


# ─────────────────────────────────────────
# ENTIDAD
# ─────────────────────────────────────────

@dataclass
class Pedido:
    usuario_id: str
    productos: list
    total: float
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    estado: str = "pendiente"   # pendiente | confirmado | fallido | cancelado
    creado_en: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


# ─────────────────────────────────────────
# REPOSITORIO
# ─────────────────────────────────────────

class PedidoRepositorio:
    def __init__(self):
        self._store: dict[str, Pedido] = {}

    def guardar(self, pedido: Pedido) -> None:
        self._store[pedido.id] = pedido

    def buscar_por_id(self, pid: str) -> Optional[Pedido]:
        return self._store.get(pid)

    def buscar_por_usuario(self, usuario_id: str) -> list[Pedido]:
        return [p for p in self._store.values() if p.usuario_id == usuario_id]

    def todos(self) -> list[Pedido]:
        return list(self._store.values())


# ─────────────────────────────────────────
# SERVICIO
# ─────────────────────────────────────────

class PedidoServicio:
    """
    Lógica de negocio de pedidos.
    Depende de interfaces, no de implementaciones concretas.
    """

    def __init__(
        self,
        repositorio: PedidoRepositorio,
        usuario_svc: IUsuarioServicio,
        pago_svc: IPagoServicio,
    ):
        self.repo = repositorio
        self.usuario_svc = usuario_svc
        self.pago_svc = pago_svc

    def crear(self, usuario_id: str, productos: list, total: float) -> tuple[Optional[str], str]:
        if not productos:
            return None, "La lista de productos no puede estar vacía."
        if total <= 0:
            return None, "El total debe ser mayor a cero."
        if not self.usuario_svc.usuario_valido(usuario_id):
            return None, f"Usuario '{usuario_id}' no existe o no está activo."

        pedido = Pedido(usuario_id=usuario_id, productos=productos, total=total)
        self.repo.guardar(pedido)
        return pedido.id, f"Pedido '{pedido.id}' creado exitosamente."

    def confirmar(self, pedido_id: str) -> tuple[bool, str]:
        pedido = self.repo.buscar_por_id(pedido_id)
        if not pedido:
            return False, f"Pedido '{pedido_id}' no encontrado."
        if pedido.estado != "pendiente":
            return False, f"El pedido ya está en estado '{pedido.estado}'."

        # Delega al módulo de pagos a través de su interfaz
        resultado = self.pago_svc.procesar_pago(pedido_id, pedido.total)
        if resultado["ok"]:
            pedido.estado = "confirmado"
            self.repo.guardar(pedido)
            return True, f"Pedido confirmado. {resultado['mensaje']}"
        else:
            pedido.estado = "fallido"
            self.repo.guardar(pedido)
            return False, f"Pedido falló. {resultado['mensaje']}"

    def cancelar(self, pedido_id: str) -> tuple[bool, str]:
        pedido = self.repo.buscar_por_id(pedido_id)
        if not pedido:
            return False, f"Pedido '{pedido_id}' no encontrado."
        if pedido.estado == "confirmado":
            return False, "No se puede cancelar un pedido ya confirmado."
        pedido.estado = "cancelado"
        self.repo.guardar(pedido)
        return True, f"Pedido '{pedido_id}' cancelado."

    def listar(self, usuario_id: str = None) -> list[dict]:
        pedidos = self.repo.buscar_por_usuario(usuario_id) if usuario_id else self.repo.todos()
        return [p.to_dict() for p in pedidos]


# ─────────────────────────────────────────
# CONTROLADOR
# ─────────────────────────────────────────

class PedidoControlador:
    """Punto de entrada (interfaz pública del módulo)."""

    def __init__(self, usuario_ctrl, pago_ctrl):
        repo = PedidoRepositorio()
        # Inyección de dependencias: recibe controladores externos
        self.servicio = PedidoServicio(repo, usuario_ctrl, pago_ctrl)

    def crear_pedido(self, usuario_id: str, productos: list, total: float) -> dict:
        pid, mensaje = self.servicio.crear(usuario_id, productos, total)
        return {"ok": pid is not None, "id": pid, "mensaje": mensaje}

    def confirmar_pedido(self, pedido_id: str) -> dict:
        ok, mensaje = self.servicio.confirmar(pedido_id)
        return {"ok": ok, "mensaje": mensaje}

    def cancelar_pedido(self, pedido_id: str) -> dict:
        ok, mensaje = self.servicio.cancelar(pedido_id)
        return {"ok": ok, "mensaje": mensaje}

    def listar_pedidos(self, usuario_id: str = None) -> list[dict]:
        return self.servicio.listar(usuario_id)
