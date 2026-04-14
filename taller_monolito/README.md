# Taller Arquitectura Monolítica — Ingeniería de Software II

## Estructura del proyecto

```
taller_monolito/
├── v1_acoplado/
│   └── main.py                  # Todo el sistema en un solo archivo
├── v2_modular/
│   ├── app.py                   # Punto de entrada y composición
│   ├── usuarios/
│   │   └── modulo.py            # Controlador + Servicio + Repositorio
│   ├── pedidos/
│   │   └── modulo.py            # Controlador + Servicio + Repositorio
│   └── pagos/
│       └── modulo.py            # Controlador + Servicio + Repositorio
├── docs/
│   └── documento_tecnico.md     # Análisis, decisiones y trade-offs
└── web_ui/
    └── index.html               # Interfaz visual interactiva
```

## Cómo ejecutar

```bash
# Versión 1 — Monolito acoplado
python v1_acoplado/main.py

# Versión 2 — Monolito modular (desde la raíz del proyecto)
python -m v2_modular.app
# o bien:
python v2_modular/app.py
```

## Diferencias clave entre versiones

| Aspecto                    | V1 Acoplado            | V2 Modular                        |
|----------------------------|------------------------|-----------------------------------|
| Archivos                   | 1 archivo              | 1 archivo por módulo              |
| Separación de capas        | Ninguna                | Controlador / Servicio / Repo     |
| Acceso entre módulos       | Directo (variables)    | A través de interfaces/protocolos |
| Testeable de forma aislada | No                     | Sí                                |
| Impacto de un cambio       | Todo el sistema        | Solo el módulo afectado           |
| Inyección de dependencias  | No                     | Sí (composición root)             |

## Respuesta a la pregunta obligatoria

> ¿Su solución realmente reduce el acoplamiento o solo reorganiza el código?

**Sí reduce el acoplamiento**, y aquí está la evidencia técnica:

1. **Protocolos explícitos (`IUsuarioServicio`, `IPagoServicio`)**: el módulo de Pedidos
   no importa las clases concretas de Usuarios ni Pagos. Solo depende de contratos
   definidos con `Protocol`. Podría reemplazarse cualquier implementación sin tocar Pedidos.

2. **Composición root en `app.py`**: es el único lugar donde los módulos se conocen entre sí.
   Ningún módulo importa a otro directamente; las dependencias se inyectan desde afuera.

3. **Las bases de datos son privadas**: en V1, cualquier función accede a `usuarios_db`,
   `pedidos_db` o `pagos_db` directamente. En V2, cada módulo encapsula su propio
   repositorio. Ningún módulo externo puede leer ni escribir en el almacenamiento ajeno.

La reorganización del código **es la consecuencia** de reducir el acoplamiento,
no la causa. La causa es la aplicación de principios: SRP, DIP e inversión de control.
