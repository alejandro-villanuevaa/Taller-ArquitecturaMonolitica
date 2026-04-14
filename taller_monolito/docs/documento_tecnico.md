# Documento Técnico — Taller Arquitectura Monolítica

## 1. Problemas identificados en la Versión 1 (Monolito Acoplado)

### 1.1 Alto acoplamiento

Las funciones de pedidos acceden directamente al diccionario `usuarios_db`:

```python
# v1_acoplado/main.py — línea ~40
if usuario_id not in usuarios_db:  # acceso directo a datos ajenos
    ...
```

Del mismo modo, `confirmar_pedido` llama `procesar_pago` de forma rígida, y
`procesar_pago` consulta `pedidos_db` directamente:

```python
def procesar_pago(pedido_id, monto):
    if pedido_id not in pedidos_db:  # acoplamiento a datos de otro dominio
        ...
```

**Consecuencia**: cambiar el formato o la fuente de datos de cualquier módulo
requiere revisar todo el archivo.

### 1.2 Ausencia de separación de responsabilidades

Una sola función puede validar, persistir y comunicarse con otros dominios.
`confirmar_pedido`, por ejemplo, valida el pedido, orquesta el pago _y_ actualiza
el estado, todo en el mismo cuerpo.

### 1.3 Dificultad para pruebas unitarias

No es posible probar `PedidoServicio` sin que existan registros en `usuarios_db`.
Las dependencias no son inyectables; están fijas en el alcance global del módulo.

### 1.4 Riesgo de cambio concentrado

| Área de cambio                | Archivos afectados en V1 |
| ----------------------------- | ------------------------ |
| Cambiar proveedor de pagos    | main.py completo         |
| Agregar validación de usuario | main.py completo         |
| Cambiar almacenamiento        | main.py completo         |

---

## 2. Decisiones de diseño en la Versión 2 (Monolito Modular)

### 2.1 Separación en módulos con capas internas

Cada módulo sigue la estructura **Controlador → Servicio → Repositorio**:

- **Repositorio**: encapsula el acceso a datos (fácil de reemplazar por una BD real).
- **Servicio**: contiene la lógica de negocio pura, sin IO.
- **Controlador**: punto de entrada público, expone una API simple hacia el exterior.

### 2.2 Protocolos como contratos entre módulos

```python
class IUsuarioServicio(Protocol):
    def usuario_valido(self, uid: str) -> bool: ...

class IPagoServicio(Protocol):
    def procesar_pago(self, pedido_id: str, monto: float) -> dict: ...
```

`PedidoServicio` depende de estos protocolos, **no** de las clases concretas.
Esto implementa el **Principio de Inversión de Dependencias (DIP)**.

### 2.3 Composición root

En `app.py`, y solo ahí, se instancian todos los módulos y se inyectan las
dependencias. El resto del sistema no sabe quién implementa qué.

### 2.4 Encapsulamiento de datos

Cada módulo gestiona su propio almacenamiento interno. Ningún módulo puede
leer ni escribir directamente en el repositorio de otro.

---

## 3. Mejoras logradas

| Métrica                            | V1 Acoplado     | V2 Modular        |
| ---------------------------------- | --------------- | ----------------- |
| Líneas por archivo (máx)           | ~110            | ~70               |
| Responsabilidades por función      | Múltiples       | Una               |
| Dependencias entre módulos         | Directas (vars) | Por interfaces    |
| Testeable de forma aislada         | No              | Sí                |
| Puntos de cambio para nuevos pagos | Todo main.py    | Solo pagos/modulo |
| Composición root clara             | No              | Sí (app.py)       |

---

## 4. Trade-offs introducidos

### 4.1 Mayor cantidad de archivos y clases

La V2 tiene ~5x más código estructural. Para un sistema tan pequeño esto puede
sentirse como sobrediseño (_over-engineering_). El beneficio real se materializa
cuando el sistema crece.

### 4.2 Curva de aprendizaje del equipo

Los `Protocol` de Python, la inyección de dependencias y la composición root
requieren mayor familiaridad con principios SOLID que un simple archivo procedural.

### 4.3 Depuración ligeramente más compleja

Al haber indirección (interfaz → implementación concreta), rastrear el flujo de
ejecución requiere conocer el grafo de dependencias definido en `app.py`.

### 4.4 No hay comunicación asíncrona

En esta versión, los módulos se comunican de forma síncrona. En un monolito
modular más maduro podría usarse un bus de eventos interno para desacoplar aún más,
pero eso introduce complejidad adicional que no está justificada aquí.

---

## 5. Respuesta a la pregunta obligatoria

> ¿Su solución realmente reduce el acoplamiento o solo reorganiza el código?

**Reduce el acoplamiento de forma verificable**, no solo reorganiza.

La prueba está en estas tres propiedades:

1. **Sustitución sin cambios**: se puede reemplazar `PagoControlador` por una
   implementación que llame a Stripe o PayPal. `PedidoServicio` no necesita
   modificarse porque depende del protocolo `IPagoServicio`, no de la clase concreta.

2. **Pruebas aisladas sin efectos secundarios**: es posible instanciar
   `PedidoServicio` con un `usuario_svc` y `pago_svc` falsos (_mocks_), sin
   tocar ningún otro módulo. En V1 eso no es posible sin parchear variables globales.

3. **Datos encapsulados**: en V1, cualquier función puede corromper `usuarios_db`
   porque es una variable global. En V2, solo `UsuarioRepositorio` escribe en su
   almacenamiento. El acoplamiento a datos es cero entre módulos.

La reorganización del código es la **consecuencia visible** de aplicar
Inversión de Dependencias, Responsabilidad Única y encapsulamiento.
El acoplamiento reducido es el **efecto real** y medible.
