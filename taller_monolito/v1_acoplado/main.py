"""
VERSIÓN 1 - MONOLITO ACOPLADO
==============================
Todo el sistema en un solo archivo.
Sin separación de responsabilidades.
Acceso directo entre componentes.
"""

import uuid
from datetime import datetime

# ─────────────────────────────────────────
# "BASE DE DATOS" en memoria (todo mezclado)
# ─────────────────────────────────────────
usuarios_db = {}
pedidos_db = {}
pagos_db = {}

# ─────────────────────────────────────────
# LÓGICA DE USUARIOS (mezclada con el resto)
# ─────────────────────────────────────────

def registrar_usuario(nombre, email):
    uid = str(uuid.uuid4())[:8]
    if any(u["email"] == email for u in usuarios_db.values()):
        print(f"[ERROR] El email {email} ya está registrado.")
        return None
    usuarios_db[uid] = {
        "id": uid,
        "nombre": nombre,
        "email": email,
        "activo": True,
        "creado_en": datetime.now().isoformat()
    }
    print(f"[USUARIO] Registrado: {nombre} (ID: {uid})")
    return uid

def obtener_usuario(uid):
    return usuarios_db.get(uid)

def listar_usuarios():
    return list(usuarios_db.values())

# ─────────────────────────────────────────
# LÓGICA DE PEDIDOS (accede directo a usuarios y pagos)
# ─────────────────────────────────────────

def crear_pedido(usuario_id, productos, total):
    # Acoplamiento: accede directamente a usuarios_db
    if usuario_id not in usuarios_db:
        print(f"[ERROR] Usuario {usuario_id} no existe.")
        return None
    if not usuarios_db[usuario_id]["activo"]:
        print(f"[ERROR] Usuario {usuario_id} no está activo.")
        return None

    pid = str(uuid.uuid4())[:8]
    pedidos_db[pid] = {
        "id": pid,
        "usuario_id": usuario_id,
        "productos": productos,
        "total": total,
        "estado": "pendiente",
        "creado_en": datetime.now().isoformat()
    }
    print(f"[PEDIDO] Creado: {pid} para usuario {usuario_id} — Total: ${total}")
    return pid

def confirmar_pedido(pedido_id):
    if pedido_id not in pedidos_db:
        print(f"[ERROR] Pedido {pedido_id} no existe.")
        return False
    # Acoplamiento: lógica de pago incrustada en pedidos
    pago_ok = procesar_pago(pedido_id, pedidos_db[pedido_id]["total"])
    if pago_ok:
        pedidos_db[pedido_id]["estado"] = "confirmado"
        print(f"[PEDIDO] {pedido_id} confirmado.")
        return True
    else:
        pedidos_db[pedido_id]["estado"] = "fallido"
        print(f"[PEDIDO] {pedido_id} falló en el pago.")
        return False

def listar_pedidos(usuario_id=None):
    if usuario_id:
        return [p for p in pedidos_db.values() if p["usuario_id"] == usuario_id]
    return list(pedidos_db.values())

# ─────────────────────────────────────────
# LÓGICA DE PAGOS (accede directo a pedidos_db)
# ─────────────────────────────────────────

def procesar_pago(pedido_id, monto):
    # Acoplamiento: consulta directamente pedidos_db
    if pedido_id not in pedidos_db:
        print(f"[PAGO] Pedido {pedido_id} no encontrado.")
        return False
    if monto <= 0:
        print(f"[PAGO] Monto inválido: {monto}")
        return False

    pay_id = str(uuid.uuid4())[:8]
    # Simulación: pagos > 1000 fallan
    exito = monto <= 1000
    pagos_db[pay_id] = {
        "id": pay_id,
        "pedido_id": pedido_id,
        "monto": monto,
        "estado": "aprobado" if exito else "rechazado",
        "procesado_en": datetime.now().isoformat()
    }
    estado = "aprobado" if exito else "rechazado"
    print(f"[PAGO] {pay_id} — Pedido {pedido_id} — ${monto} — {estado}")
    return exito

def historial_pagos(pedido_id=None):
    if pedido_id:
        return [p for p in pagos_db.values() if p["pedido_id"] == pedido_id]
    return list(pagos_db.values())

# ─────────────────────────────────────────
# PUNTO DE ENTRADA — DEMO
# ─────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("   DEMO — MONOLITO ACOPLADO")
    print("=" * 50)

    # Registrar usuarios
    u1 = registrar_usuario("Ana García", "ana@email.com")
    u2 = registrar_usuario("Luis Pérez", "luis@email.com")
    registrar_usuario("Ana García", "ana@email.com")  # duplicado

    print()

    # Crear pedidos
    p1 = crear_pedido(u1, ["Laptop", "Mouse"], 800)
    p2 = crear_pedido(u1, ["Monitor", "Teclado"], 1200)
    p3 = crear_pedido(u2, ["Audífonos"], 150)
    crear_pedido("id_falso", ["X"], 100)

    print()

    # Confirmar pedidos (dispara pagos internamente)
    confirmar_pedido(p1)  # debe aprobar (800 <= 1000)
    confirmar_pedido(p2)  # debe rechazar (1200 > 1000)
    confirmar_pedido(p3)  # debe aprobar (150 <= 1000)

    print()

    # Resumen
    print("── Usuarios ──")
    for u in listar_usuarios():
        print(f"  {u['id']} | {u['nombre']} | {u['email']}")

    print("\n── Pedidos ──")
    for p in listar_pedidos():
        print(f"  {p['id']} | usuario={p['usuario_id']} | ${p['total']} | {p['estado']}")

    print("\n── Pagos ──")
    for pg in historial_pagos():
        print(f"  {pg['id']} | pedido={pg['pedido_id']} | ${pg['monto']} | {pg['estado']}")
