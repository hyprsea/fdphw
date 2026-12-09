# Pruebas y depuración

## Metadata y propósito

| Grupo     | TIID0102                                                      |
| --------- | ------------------------------------------------------------- |
| Docente   | Mtra. Yeniza Sarahi Montoya Martínez                          |
| Etapa     | Implementación (pruebas y depuración)                         |
| Programa  | `app.py` (versión con ventanas) con las reglas de `db.py`     |
| Código    | https://github.com/hyprsea/fdphw                              |
| Fecha     | 2 de diciembre de 2026 · actualizado el 9 de diciembre        |

**Objetivo:** comprobar que la lógica del programa hace lo que pide la Planeación antes de entregarlo, y encontrar y corregir errores. Primero se revisa el diseño con las técnicas de prueba y depuración, y después se revisa que el diseño cumpla los principios básicos.

**Qué se prueba.** El programa principal es `app.py`. Al abrirlo pide usuario y contraseña. Después muestra una barra lateral con las secciones Inicio, Registrar orden, Consultar orden, Actualizar estado, Registrar pago, Entregar equipo, Pendientes y Configuración. Todas las pantallas usan las mismas funciones de `db.py`, así que las pruebas se hacen sobre esas funciones:

| Proceso | Función | Pantalla de `app.py` |
| ------- | ------- | -------------------- |
| P1 Iniciar sesión | `verificar_login()` | Inicio de sesión |
| P2 Cambiar contraseña | `cambiar_contrasena()` | Configuración → Cuenta |
| P3 Registrar orden | `crear_orden()` | Registrar orden |
| P4 Registrar pago | `registrar_pago()` | Registrar pago |
| P5 Entregar equipo | `entregar()` | Entregar equipo |
| P6 Resumen de Inicio | `resumen()` + `pantalla_inicio()` | Inicio |

---

## Técnicas de prueba y depuración

### 1. Prueba al pseudocódigo

Se escribe el pseudocódigo de cada proceso y se recorre a mano con un caso normal, un caso límite y un caso de error, antes de verlo en el programa.

#### P1 Iniciar sesión

```
INICIO IniciarSesion
    LEER usuario, contrasena
    fila ← BUSCAR en usuarios donde usuario = usuario sin espacios
    SI fila no existe ENTONCES
        MOSTRAR "Usuario o contraseña incorrectos"
        TERMINAR
    hash_calculado ← HASH(contrasena, fila.sal)
    SI hash_calculado = fila.contrasena_hash ENTONCES
        ABRIR la ventana principal
        SI fila.contrasena_default = 1 ENTONCES
            MOSTRAR aviso "Estás usando la contraseña de fábrica"
    SI NO
        MOSTRAR "Usuario o contraseña incorrectos"
        BORRAR el campo de contraseña
FIN
```

#### P2 Cambiar contraseña

```
INICIO CambiarContrasena
    LEER actual, nueva, confirmar
    SI nueva ≠ confirmar ENTONCES MOSTRAR "Las contraseñas nuevas no coinciden"; TERMINAR
    SI IniciarSesion(usuario, actual) falla ENTONCES MOSTRAR "La contraseña actual es incorrecta"; TERMINAR
    SI nueva está vacía O LONGITUD(nueva) < 10 ENTONCES MOSTRAR el error; TERMINAR
    SI nueva = actual ENTONCES MOSTRAR "Debe ser distinta de la actual"; TERMINAR
    sal ← NUEVA_SAL()
    GUARDAR HASH(nueva, sal), sal y contrasena_default ← 0
FIN
```

#### P3 Registrar orden

```
INICIO RegistrarOrden
    LEER tipo_servicio, articulo, marca, modelo, costo, anticipo, (demás datos)
    SI falta algún dato obligatorio ENTONCES MOSTRAR "Faltan datos"; TERMINAR
    SI costo < 0 O anticipo < 0 ENTONCES MOSTRAR "No pueden ser negativos"; TERMINAR
    SI anticipo > costo ENTONCES MOSTRAR "El anticipo no puede ser mayor al costo"; TERMINAR
    saldo ← costo − anticipo
    folio ← último folio + 1
    GUARDAR la orden con estado "Recibido" y fecha de hoy
    MOSTRAR folio
FIN
```

#### P4 Registrar pago

```
INICIO RegistrarPago
    LEER folio, monto, forma_pago
    orden ← BUSCAR orden por folio
    SI orden no existe ENTONCES MOSTRAR "Folio no encontrado"; TERMINAR
    SI monto ≤ 0 ENTONCES MOSTRAR "El pago debe ser mayor a cero"; TERMINAR
    SI monto > orden.saldo ENTONCES MOSTRAR "El pago es mayor al saldo"; TERMINAR
    saldo ← orden.saldo − monto
    GUARDAR el pago y el saldo nuevo
    MOSTRAR saldo
FIN
```

#### P5 Entregar equipo

```
INICIO EntregarEquipo
    LEER folio
    orden ← BUSCAR orden por folio
    SI orden no existe ENTONCES MOSTRAR "Folio no encontrado"; TERMINAR
    SI orden.estado ≠ "Listo" ENTONCES MOSTRAR "El equipo aún no está listo"; TERMINAR
    SI orden.saldo > 0 ENTONCES MOSTRAR "Falta pagar $saldo"; TERMINAR
    fin_garantia ← hoy + 30 días
    GUARDAR estado ← "Entregado", fecha_entrega ← hoy, fin_garantia
    MOSTRAR la nota de entrega con fin_garantia
FIN
```

#### P6 Resumen de Inicio

```
INICIO ResumenInicio
    ordenes ← todas las órdenes con estado ≠ "Entregado"
    total_pendientes ← CONTAR(ordenes)
    total_listas ← CONTAR(ordenes con estado = "Listo")
    total_por_cobrar ← SUMA(saldo de ordenes)
    MOSTRAR las tres tarjetas
FIN
```

#### Casos recorridos a mano

| Proceso | Caso | Entrada | Resultado esperado | ¿Coincide con el programa? |
| ------- | ---- | ------- | ------------------ | -------------------------- |
| P1 | Normal | admin / admin12345 | Entra y muestra el aviso de contraseña de fábrica | Sí |
| P1 | Error | admin / x | "Usuario o contraseña incorrectos" | Sí |
| P1 | Error | nadie / admin12345 | El mismo mensaje (no revela si el usuario existe) | Sí |
| P1 | Límite | " admin " (con espacios) | Entra: se quitan los espacios del usuario | Sí |
| P2 | Normal | admin12345 → nuevaclave123 | Se cambia y desaparece el aviso | Sí |
| P2 | Error | actual incorrecta | "La contraseña actual es incorrecta" | Sí |
| P2 | Límite | nueva de 5 caracteres | "Mínimo 10 caracteres" | Sí |
| P2 | Error | nueva = actual | "Debe ser distinta de la actual" | Sí |
| P3 | Normal | costo 1500, anticipo 200 | Folio 1, saldo 1300, estado Recibido | Sí |
| P3 | Límite | costo 300, anticipo 300 | Se guarda con saldo 0 | Sí |
| P3 | Error | costo 500, anticipo 800 | "El anticipo no puede ser mayor al costo" | Sí |
| P3 | Error | costo −1 | "No pueden ser negativos" | Sí |
| P4 | Error | pago 0 | "El pago debe ser mayor a cero" | Sí |
| P4 | Error | pago 2000 con saldo 1300 | "El pago es mayor al saldo ($1,300.00)" | Sí |
| P5 | Error | orden en "Recibido" | "El equipo aún no está listo" | Sí |
| P5 | Error | folio 99 | "Folio no encontrado" | Sí |

---

### 2. Pruebas de escritorio

Se sigue el programa con papel y lápiz, con datos de una orden real de ejemplo, y se anota el valor de cada variable en cada paso. El resultado final se compara con lo que da el programa.

**Escenario:** Ana (tel. 771 111 2222) deja un Samsung A52 para reparación. Costo $1,500, anticipo $200 en efectivo. Después paga $500 por transferencia y $800 en efectivo, y recoge su equipo.

| Paso | Acción | folio | costo | anticipo | monto | saldo | estado | fin_garantia | Salida |
| ---- | ------ | ----- | ----- | -------- | ----- | ----- | ------ | ------------ | ------ |
| 1 | Registrar orden | 1 | 1500 | 200 | – | 1300 | Recibido | – | Folio 0001 |
| 2 | Pago de $0 | 1 | | | 0 | 1300 | Recibido | – | "El pago debe ser mayor a cero" |
| 3 | Pago de $2,000 | 1 | | | 2000 | 1300 | Recibido | – | "El pago es mayor al saldo ($1,300.00)" |
| 4 | Pago de $500 | 1 | | | 500 | 800 | Recibido | – | Saldo $800 |
| 5 | Pago de $800 | 1 | | | 800 | 0 | Recibido | – | Saldo $0 |
| 6 | Entregar | 1 | | | | 0 | Recibido | – | "El equipo aún no está listo" |
| 7 | Actualizar estado | 1 | | | | 0 | Listo | – | Estado actualizado |
| 8 | Entregar | 1 | | | | 0 | Entregado | 2027-01-01 | Nota de entrega |

**Resultado:** el saldo final (0) y la fecha de garantía (2 dic 2026 + 30 días = 1 ene 2027) calculados a mano son iguales a los que dio el programa.

---

### 3. Depuración

#### 3.1 Revisión manual del código (Docente)

La docente revisa el código directamente. Para facilitarlo, esta es la lista de puntos que el equipo revisó antes, con espacio para sus observaciones.

| # | Punto a revisar | Dónde | Revisión del equipo | Observaciones de la docente |
| - | --------------- | ----- | ------------------- | --------------------------- |
| 1 | Nombres de variables y funciones claros y en español | Todos los archivos | Cumple | |
| 2 | Cada función tiene un comentario que dice qué hace | `db.py`, `app.py` | Cumple | |
| 3 | Validaciones antes de guardar (anticipo, pagos, entrega) | `db.py` | Cumple | |
| 4 | Las contraseñas de usuario no se guardan tal cual (hash con sal) | `db.py` | Cumple | |
| 5 | La contraseña del equipo no aparece en tickets ni reportes | `taller.py` | Cumple | |
| 6 | Mensajes de error entendibles para el usuario | `db.py` | Cumple (H1 corregido el 9 de diciembre) | |
| 7 | La base de datos se cierra al salir | `app.py` (`finally`) | Cumple | |
| 8 | Consultas SQL con parámetros (`?`), sin pegar texto del usuario | `db.py` | Cumple | |

#### 3.2 Rastreo de variables

Se ejecuta el programa paso a paso (con `print()` o con el depurador de Visual Studio Code) y se observa cómo cambian las variables dentro de una función.

**Rastreo de `registrar_pago(conn, folio=1, monto=500, forma_pago="Transferencia")`:**

| Línea | Instrucción | orden["saldo"] | monto | saldo |
| ----- | ----------- | -------------- | ----- | ----- |
| 1 | `orden = obtener_orden(conn, folio)` | 1300.0 | – | – |
| 2 | `monto = a_numero(monto, "pago")` | 1300.0 | 500.0 | – |
| 3 | `if monto <= 0` → Falso | 1300.0 | 500.0 | – |
| 4 | `if monto > orden["saldo"]` → Falso | 1300.0 | 500.0 | – |
| 5 | `saldo = round(orden["saldo"] - monto, 2)` | 1300.0 | 500.0 | 800.0 |
| 6 | Guardar el pago y el saldo; `return saldo` | 1300.0 | 500.0 | 800.0 |

**Rastreo de `pantalla_inicio()` con 2 órdenes pendientes** (folio 2: En revisión, saldo $800; folio 3: Listo, saldo $0):

| Variable | Valor |
| -------- | ----- |
| `resumen["pendientes"]` | 2 (`COUNT(*)` de las órdenes sin entregar) |
| `resumen["listas"]` | 1 (las que tienen estado "Listo") |
| `resumen["por_cobrar"]` | 800.0 → se muestra "$800.00" |
| `self.usuario["contrasena_default"]` | 0 → no se muestra el aviso |

**Rastreo de `verificar_login(conn, "admin", "x")`:**

| Variable | Valor |
| -------- | ----- |
| `fila` | el usuario admin |
| `sal` | 32 caracteres hexadecimales |
| `hash_calculado` | distinto de `hash_guardado` |
| Resultado | `None` → la ventana muestra "Usuario o contraseña incorrectos" |

#### 3.3 Análisis del diagrama de flujo

Se compara cada diagrama de `docs/diagramas.md` con el código para revisar que sigan diciendo lo mismo.

| Diagrama | ¿Coincide con el código? | Observación |
| -------- | ------------------------ | ----------- |
| General | Sí (corregido) | Ya hay un diagrama general de `app.py` (login → ventana principal → barra lateral) además del menú de `taller.py` (H3). |
| A Registrar orden | Sí | Mismas validaciones que `crear_orden()`. |
| B Entregar equipo | Sí | En `db.py` el cobro del saldo es un paso aparte (`registrar_pago()`), y `entregar()` solo revisa que el saldo sea 0. |
| C Inicio de sesión | Sí (corregido) | Se quitó la nota vieja, el aviso de contraseña de fábrica ya sale en Inicio y se agregó el límite de 5 intentos (H3, H4). |
| D Cambiar contraseña | Sí (corregido) | Se agregó el paso que revisa que la nueva y su confirmación coincidan (H3). |
| E Configuración | Sí | |
| F Migraciones | Sí | |
| G Clave de cifrado | Sí | |

#### Hallazgos y correcciones

| # | Hallazgo | Técnica que lo encontró | Corrección | Estado |
| - | -------- | ----------------------- | ---------- | ------ |
| H1 | Si el costo no es un número (por ejemplo "abc"), `crear_orden()` muestra un mensaje en inglés: *could not convert string to float*. | Prueba al pseudocódigo | Validar en la pantalla de Registrar orden que costo y anticipo sean números, o atrapar el error en `crear_orden()` y mostrar "El costo y el anticipo deben ser números". | Corregido: `a_numero()` en `db.py` da "El costo debe ser un número". |
| H2 | Una orden en "Listo" puede regresar a "Recibido". | Prueba de escritorio | Por definir con el taller: si se permite (por ejemplo, el equipo vuelve a fallar) o si los estados solo avanzan. | Pendiente con el taller |
| H3 | Falta el diagrama general de `app.py`, y los diagramas C y D tienen notas viejas. | Análisis del diagrama de flujo | Agregar el diagrama general de la versión con ventanas y actualizar C y D. | Corregido en `docs/diagramas.md` |
| H4 | El login no limita los intentos fallidos. | Revisión manual | Esperar unos segundos después de 5 intentos fallidos. | Corregido: el botón Entrar se apaga 30 s |
| H5 | Un folio muy largo (20 dígitos) en Consultar o en la terminal cerraba el programa con un error de SQLite. | Revisión manual (9 dic) | `a_folio()` solo acepta folios de hasta 9 dígitos. | Corregido |
| H6 | Se podía escribir "inf" como costo y se guardaba un costo infinito. | Revisión manual (9 dic) | `a_numero()` y `ui.pedir_numero()` rechazan "inf" y "nan". | Corregido |
| H7 | La contraseña del equipo se guardaba sin cifrar: `cifrado.py` existía pero no estaba conectado. | Revisión manual (9 dic) | `crear_orden()` la cifra, `obtener_orden()` la descifra y las contraseñas viejas se cifran al abrir. | Corregido |
| H8 | Si se abría el programa desde otra carpeta, creaba ahí un `taller.db` vacío y otra clave. | Revisión manual (9 dic) | `taller.db`, `taller.key` y `tickets/` siempre se crean en la carpeta del programa. | Corregido |
| H9 | SQLite no revisaba que una orden fuera de un cliente que existe (llaves foráneas apagadas). | Revisión manual (9 dic) | `conectar()` activa `PRAGMA foreign_keys`. | Corregido |
| H10 | El README pedía Python 3.8, pero `cryptography` ya no funciona con esa versión. | Revisión manual (9 dic) | El README pide Python 3.10 o más nuevo. | Corregido |

**Pruebas automáticas:** además de las pruebas a mano, `python3 pruebas.py` corre 41 pruebas de las reglas de `db.py` y `cifrado.py` en una base de datos en memoria (8 nuevas el 9 de diciembre por los hallazgos H1, H5, H6, H7 y H9). Al 9 de diciembre de 2026 pasan todas.

---

## Pruebas básicas de diseño

El diseño es el proceso con el que se define cómo debe funcionar un sistema de software. Estas pruebas revisan que el diseño del programa cumpla seis principios.

| Principio | Qué significa | Cómo lo cumple el programa | ¿Cumple? |
| --------- | ------------- | -------------------------- | -------- |
| **Estructura lógica** | Seguir una secuencia coherente y comprensible. | El orden de las secciones sigue el trabajo del taller: iniciar sesión → registrar → consultar → actualizar estado → cobrar → entregar. Cada proceso tiene su diagrama de flujo. | Sí |
| **Modularidad** | Dividir el sistema en módulos independientes, cada uno con una responsabilidad. | `app.py` solo dibuja las ventanas, `db.py` solo guarda y valida datos, `cifrado.py` solo cifra (y `db.py` lo usa para la contraseña del equipo) y `pruebas.py` solo prueba. Por eso `db.py` se puede probar sin abrir ninguna ventana. | Sí |
| **Simplicidad** | Hacer sus funciones de forma clara, sin procesos innecesarios que causen problemas al usuario. | Una barra lateral con 8 secciones, Inicio con solo 3 números (pendientes, listas, por cobrar) y mensajes de error que dicen qué corregir. No hay que instalar un servidor: la base de datos es un solo archivo. | Sí |
| **Reutilización** | Usar componentes o funciones en varias partes del sistema en lugar de escribirlos de nuevo. | Las versiones de ventanas y de terminal usan las mismas funciones de `db.py`. `verificar_login()` se usa en el login y otra vez en `cambiar_contrasena()`. `crear_tarjeta()` dibuja las tres tarjetas de Inicio. | Sí |
| **Mantenibilidad** | Facilitar la corrección de errores, las actualizaciones y las funciones nuevas. | Los ajustes están en constantes (`DIAS_GARANTIA`, `ESTADOS`, `SERVICIOS`), las migraciones actualizan la base sin borrar datos, hay 41 pruebas automáticas y el código está en GitHub con revisión antes de unir cambios. | Sí |
| **Escalabilidad** | Crecer para atender más usuarios y funciones nuevas sin reconstruir el sistema. | Agregar una sección es sumar un nombre a `SECCIONES` y su pantalla. La tabla `usuarios` ya permite más de un usuario. Si el taller crece, se puede cambiar SQLite por otra base de datos sin tocar las pantallas, porque todo pasa por `db.py`. | Parcial: por ahora es para una sola computadora. |

---
### Referencias
- Diagramas de flujo: [diagramas.md](diagramas.md)
- Código: `app.py`, `db.py`, `cifrado.py`, `pruebas.py`
