"""
VERSIÓN 2 — MONOLITO MODULAR
==============================
El ensamblaje de módulos ocurre AQUÍ, en un solo lugar.
Cada módulo desconoce la implementación de los demás.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from v2_modular.usuarios.modulo import UsuarioControlador
from v2_modular.pagos.modulo import PagoControlador
from v2_modular.pedidos.modulo import PedidoControlador


def ensamblar_aplicacion():
    """
    Composición root: único lugar donde los módulos se conocen entre sí.
    Los módulos solo dependen de protocolos/interfaces, no de clases concretas.
    """
    usuarios = UsuarioControlador()
    pagos = PagoControlador()
    pedidos = PedidoControlador(usuario_ctrl=usuarios, pago_ctrl=pagos)
    return usuarios, pedidos, pagos


def imprimir_seccion(titulo):
    print(f"\n{'─' * 50}")
    print(f"  {titulo}")
    print('─' * 50)


if __name__ == "__main__":
    print("=" * 50)
    print("   DEMO — MONOLITO MODULAR")
    print("=" * 50)

    usuarios, pedidos, pagos = ensamblar_aplicacion()

    # ── Usuarios ──────────────────────────────
    imprimir_seccion("REGISTRAR USUARIOS")
    r1 = usuarios.registrar_usuario("Ana García", "ana@email.com")
    print(f"  {r1['mensaje']}")
    r2 = usuarios.registrar_usuario("Luis Pérez", "luis@email.com")
    print(f"  {r2['mensaje']}")
    r_dup = usuarios.registrar_usuario("Ana García", "ana@email.com")
    print(f"  {r_dup['mensaje']}")

    u1 = r1["id"]
    u2 = r2["id"]

    # ── Pedidos ───────────────────────────────
    imprimir_seccion("CREAR PEDIDOS")
    p1 = pedidos.crear_pedido(u1, ["Laptop", "Mouse"], 800)
    print(f"  {p1['mensaje']}")
    p2 = pedidos.crear_pedido(u1, ["Monitor", "Teclado"], 1200)
    print(f"  {p2['mensaje']}")
    p3 = pedidos.crear_pedido(u2, ["Audífonos"], 150)
    print(f"  {p3['mensaje']}")
    p_invalido = pedidos.crear_pedido("id_falso", ["X"], 100)
    print(f"  {p_invalido['mensaje']}")

    # ── Confirmar ─────────────────────────────
    imprimir_seccion("CONFIRMAR PEDIDOS")
    print(f"  {pedidos.confirmar_pedido(p1['id'])['mensaje']}")   # aprueba
    print(f"  {pedidos.confirmar_pedido(p2['id'])['mensaje']}")   # rechaza (> 1000)
    print(f"  {pedidos.confirmar_pedido(p3['id'])['mensaje']}")   # aprueba
    print(f"  {pedidos.cancelar_pedido(p1['id'])['mensaje']}")    # ya confirmado

    # ── Resumen ───────────────────────────────
    imprimir_seccion("RESUMEN — USUARIOS")
    for u in usuarios.listar_usuarios():
        print(f"  {u['id']} | {u['nombre']} | {u['email']}")

    imprimir_seccion("RESUMEN — PEDIDOS")
    for p in pedidos.listar_pedidos():
        print(f"  {p['id']} | usuario={p['usuario_id']} | ${p['total']} | {p['estado']}")

    imprimir_seccion("RESUMEN — PAGOS")
    for pg in pagos.historial_pagos():
        print(f"  {pg['id']} | pedido={pg['pedido_id']} | ${pg['monto']} | {pg['estado']}")
