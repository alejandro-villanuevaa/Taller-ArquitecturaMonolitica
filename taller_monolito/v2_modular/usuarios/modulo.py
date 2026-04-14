"""
MÓDULO: Usuarios
================
Alta cohesión: solo gestiona usuarios.
Sin dependencias directas a otros módulos.
"""

import uuid
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Usuario:
    nombre: str
    email: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    activo: bool = True
    creado_en: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


class UsuarioRepositorio:
    """Capa de acceso a datos para usuarios."""

    def __init__(self):
        self._store: dict[str, Usuario] = {}

    def guardar(self, usuario: Usuario) -> None:
        self._store[usuario.id] = usuario

    def buscar_por_id(self, uid: str) -> Optional[Usuario]:
        return self._store.get(uid)

    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        return next((u for u in self._store.values() if u.email == email), None)

    def todos(self) -> list[Usuario]:
        return list(self._store.values())


class UsuarioServicio:
    """Lógica de negocio de usuarios."""

    def __init__(self, repositorio: UsuarioRepositorio):
        self.repo = repositorio

    def registrar(self, nombre: str, email: str) -> tuple[Optional[str], str]:
        if not nombre or not email:
            return None, "Nombre y email son obligatorios."
        if self.repo.buscar_por_email(email):
            return None, f"El email '{email}' ya está registrado."
        usuario = Usuario(nombre=nombre, email=email)
        self.repo.guardar(usuario)
        return usuario.id, f"Usuario '{nombre}' registrado exitosamente."

    def obtener(self, uid: str) -> Optional[dict]:
        u = self.repo.buscar_por_id(uid)
        return u.to_dict() if u else None

    def existe_y_activo(self, uid: str) -> bool:
        u = self.repo.buscar_por_id(uid)
        return u is not None and u.activo

    def listar(self) -> list[dict]:
        return [u.to_dict() for u in self.repo.todos()]


class UsuarioControlador:
    """Punto de entrada (interfaz pública del módulo)."""

    def __init__(self):
        repo = UsuarioRepositorio()
        self.servicio = UsuarioServicio(repo)

    def registrar_usuario(self, nombre: str, email: str) -> dict:
        uid, mensaje = self.servicio.registrar(nombre, email)
        return {"ok": uid is not None, "id": uid, "mensaje": mensaje}

    def obtener_usuario(self, uid: str) -> dict:
        datos = self.servicio.obtener(uid)
        return {"ok": datos is not None, "datos": datos}

    def usuario_valido(self, uid: str) -> bool:
        """Interfaz expuesta a otros módulos (contrato mínimo)."""
        return self.servicio.existe_y_activo(uid)

    def listar_usuarios(self) -> list[dict]:
        return self.servicio.listar()
