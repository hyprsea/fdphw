# Taller: registro de órdenes de servicio

Programa en Python para un taller de reparación de celulares. Tiene dos versiones que
comparten la misma base de datos: la versión con ventanas (`app.py`, la principal) y la
primera versión, de terminal (`taller.py`). Registra a cada cliente y cada equipo que llega, le da un **folio**, guarda el **anticipo**, lleva el **estado**
de la reparación y el **saldo**, y al entregar calcula la **garantía**.

Proyecto de Fundamentos de Programación · UPP · Grupo TIID0102.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 📱 Taller de reparación  ·  Menú principal
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   1  Registrar orden
   2  Consultar orden
   3  Actualizar estado
   4  Registrar pago
   5  Entregar equipo
   6  Órdenes pendientes
   0  Salir

 3 órdenes pendientes

 Elige una opción:
```

## 1. Qué necesitas

**Python 3.10 o más nuevo** (`cryptography` ya no funciona con 3.8) y dos bibliotecas que se instalan una sola vez:
`customtkinter` (las ventanas) y `cryptography` (cifra la contraseña de los equipos).
La base de datos (`sqlite3`) viene incluida en Python.

```sh
pip install -r requirements.txt
```

Para revisar que lo tienes, abre una terminal y escribe:

```sh
python3 --version        # en Windows: python --version
```

## 2. Descargar el programa

```sh
git clone https://github.com/hyprsea/fdphw.git
cd fdphw
```

(O descarga el ZIP desde GitHub con el botón **Code → Download ZIP** y descomprímelo.)

## 3. Abrir el programa

```sh
python3 taller.py        # en Windows: python taller.py
```

La primera vez se crean `taller.db` (ahí se guarda todo) y `taller.key` (la clave que cifra
las contraseñas de los equipos), siempre en la carpeta del programa, aunque lo abras desde
otra carpeta. Si cierras el programa, los datos siguen ahí la próxima vez.

En Windows usa **Windows Terminal** para que se vean los colores.

### 3.1 Versión con ventanas (la principal)

```sh
python3 app.py        # en Windows: python app.py
```

Al abrirla pide usuario y contraseña. Después de 5 intentos fallidos, el botón Entrar se
apaga 30 segundos. La primera vez se crea el usuario `admin` con la
contraseña `admin12345` (se cambian en `USUARIO_DEFAULT` y `CONTRASENA_DEFAULT`, en `db.py`).

**Configuración:** reúne las opciones del programa. Por ahora permite cambiar la contraseña del usuario. Si aún usas la contraseña de fábrica (admin12345), un aviso en Inicio te lleva ahí.

Las dos versiones hacen lo mismo y usan la misma base de datos (`taller.db`) y los mismos
tickets. Secciones de la barra lateral:

| Sección | Qué hace |
|---|---|
| **Inicio** | Resumen: órdenes pendientes, listas para entregar y saldo por cobrar. |
| **Registrar orden** | Escribe el teléfono y presiona Enter: si el cliente existe, llena su nombre y correo. Llena los datos del equipo y presiona *Guardar orden*. Genera el folio y el ticket. |
| **Consultar orden** | Busca por folio, nombre, teléfono o IMEI. Si hay varias, presiona un folio para ver todos sus datos (aquí, y solo aquí, se ve la contraseña del equipo). |
| **Actualizar estado** | Escribe el folio, *Buscar*, elige el estado nuevo y *Guardar estado*. |
| **Registrar pago** | Escribe el folio, *Buscar*, el monto y la forma de pago, y *Guardar pago*. |
| **Entregar equipo** | Escribe el folio y *Buscar*. Si está Listo y debe algo, *Cobrar y entregar* cobra el saldo y entrega; si no debe, *Entregar*. Genera la nota con la garantía. |
| **Pendientes** | Tabla de lo que falta por entregar y el total por cobrar. |
| **Configuración** | Cambiar la contraseña del usuario. |

## 4. Cómo se usa, paso a paso

Escribe el número de la opción y presiona Enter. Al terminar cada opción, Enter te regresa al menú.

| Opción | Qué hace | Qué te pide |
|---|---|---|
| **1 Registrar orden** | Da de alta un equipo nuevo y genera su folio y su ticket. | Teléfono del cliente (si ya existe, lo reconoce). Si es nuevo: nombre y correo. Luego: tipo de servicio, artículo, marca, modelo, IMEI, accesorios, contraseña, observaciones, costo, anticipo y forma del anticipo. |
| **2 Consultar orden** | Busca una orden y muestra su estado y saldo. | Folio, parte del nombre, teléfono o IMEI. |
| **3 Actualizar estado** | Cambia el estado: Recibido → En revisión → En reparación → Listo. | Folio y nuevo estado. |
| **4 Registrar pago** | Guarda un abono y baja el saldo. | Folio, monto y forma de pago. |
| **5 Entregar equipo** | Entrega el equipo, pone la fecha de garantía e imprime la nota. Solo deja entregar si está **Listo**; si hay saldo, pide el pago antes. | Folio (y pago si debe algo). |
| **6 Órdenes pendientes** | Lista lo que no se ha entregado y el total por cobrar. | Nada. |
| **0 Salir** | Cierra la base de datos y sale. `Ctrl-C` también sale sin perder datos. | Nada. |

Los tickets se guardan como texto en la carpeta `tickets/` (por ejemplo
`tickets/folio-0001-recepcion.txt`). Ábrelos y mándalos a imprimir.

**Privacidad:** la contraseña del equipo se guarda **cifrada** en `taller.db` y solo aparece
al consultar una orden (opción 2 con un solo resultado). No sale en los tickets ni en el
reporte de pendientes. Si la base tenía contraseñas guardadas sin cifrar, se cifran solas
la próxima vez que se abre el programa.

## 5. Qué hace cada archivo

| Archivo | Para qué sirve |
|---|---|
| `taller.py` | El programa principal: el menú y una función por cada opción. Sigue los diagramas de flujo. |
| `db.py` | Todo lo de la base de datos: crear las tablas, guardar, buscar y las reglas (el anticipo no puede ser mayor al costo, no se entrega si debe, etc.). No dibuja nada. |
| `ui.py` | Cómo se ve en la terminal: encabezado, colores, tablas y las funciones que piden datos. |
| `pruebas.py` | Pruebas automáticas de las reglas de `db.py`. |
| `docs/diagramas.md` | Diagramas de flujo (general, A y B) en Mermaid. |
| `docs/pruebas.md` | Pruebas y depuración: pseudocódigo, pruebas de escritorio, rastreo de variables, análisis de diagramas y pruebas de diseño. |
| `docs/reporte-final.pdf` | Reporte final del proyecto: las seis etapas de la metodología, quién hizo qué y uso de IA. |
| `taller.db` | Se crea solo. Es la base de datos con los clientes, órdenes y pagos. |
| `taller.key` | Se crea solo. La clave que cifra las contraseñas de los equipos. No se sube a GitHub. |
| `tickets/` | Se crea sola. Los tickets de recepción y las notas de entrega. |
| `app.py` | La versión con ventanas: login, ventana principal y sus pantallas (customtkinter). |
| `requirements.txt` | Las bibliotecas que hay que instalar para `app.py`. |
| `cifrado.py` | Cifra y descifra la contraseña de cada equipo (la usa `db.py`). Guarda la clave en `taller.key`. |

### Funciones principales

**`taller.py`**

| Función | Opción | Qué hace |
|---|---|---|
| `main()` | — | Abre la base de datos y repite el menú hasta que eliges 0 (diagrama general). |
| `opcion_registrar()` | 1 | Diagrama A: cliente, datos del equipo, validaciones, folio y ticket. |
| `opcion_consultar()` | 2 | Busca y muestra una orden o una lista de órdenes. |
| `opcion_estado()` | 3 | Cambia el estado. |
| `opcion_pago()` | 4 | Registra un abono. |
| `opcion_entregar()` | 5 | Diagrama B: revisa estado y saldo, cobra lo pendiente y calcula la garantía. |
| `opcion_pendientes()` | 6 | Reporte de lo que falta por entregar. |
| `guardar_ticket()` | 1 y 5 | Escribe el ticket en `tickets/` y lo muestra. |

**`db.py`**

| Función | Qué hace |
|---|---|
| `conectar()` | Abre `taller.db`, crea las tablas si no existen, aplica las migraciones y cifra las contraseñas viejas. |
| `a_numero()` / `a_folio()` | Convierten lo que escribe el usuario en cantidad o folio, con mensajes de error en español. |
| `buscar_cliente()` / `crear_cliente()` | Encuentra a un cliente por teléfono o lo da de alta. |
| `crear_orden()` | Valida los datos, calcula `saldo = costo − anticipo`, cifra la contraseña del equipo, asigna folio y estado "Recibido". |
| `obtener_orden()` / `buscar_ordenes()` | Busca por folio, nombre, teléfono o IMEI. `obtener_orden()` es la única que regresa la contraseña descifrada. |
| `cambiar_estado()` | Cambia el estado (menos "Entregado", que solo pone `entregar()`). |
| `registrar_pago()` | Guarda el pago en `pagos` y baja el saldo. No deja pagar de más. |
| `entregar()` | Solo si está "Listo" y el saldo es 0: marca "Entregado" y calcula el fin de garantía. |
| `pendientes()` | Todas las órdenes sin entregar. |
| `resumen()` | En una sola consulta: cuántas órdenes faltan, cuántas están listas y cuánto falta por cobrar (Inicio y menú). |
| `nueva_sal() / hashear()`| Crean una sal aleatoria y convierten la contraseña en un hash, para no guardarla tal cual. |
|`crear_usuario()`| Guarda un usuario nuevo (contraseña de mínimo 10 caracteres). |
|`verificar_login()`| Revisa usuario y contraseña; devuelve el usuario o `None`. |
|`cambiar_contrasena()`| Cambia la contraseña si la actual es correcta y la nueva es válida y distinta. |

### La base de datos

```
clientes (id, nombre, telefono, correo)
   │ 1
   │ un cliente puede tener muchas órdenes
   │ n
ordenes (folio, id_cliente, tipo_servicio, articulo, marca, modelo, imei, accesorios,
         contrasena, observaciones, costo_estimado, anticipo, tipo_anticipo, saldo,
         estado, fecha_recepcion, fecha_entrega, fin_garantia)
   │ 1
   │ una orden puede tener muchos pagos
   │ n
pagos (id, folio, fecha, monto, forma_pago)
usuarios (id, usuario, contrasena_hash, sal, contrasena_default)
```

## 6. Probar que todo funciona

```sh
python3 pruebas.py
```

Corre 41 pruebas (registrar, buscar, pagos, entrega, validaciones, usuarios, contraseñas,
migraciones, cifrado, etc.) en una base de datos en memoria y con una clave temporal, sin
tocar `taller.db` ni `taller.key`. Si todas dicen `ok`, las reglas funcionan.

## 7. Respaldo

Los datos están en `taller.db` y la clave de cifrado en `taller.key`. Para respaldar, copia
**los dos** a una USB o a la nube al final del día: sin `taller.key` no se pueden leer las
contraseñas de los equipos. Para restaurar, pon las copias en la carpeta del programa.

## 8. Ajustes

- **Días de garantía:** `DIAS_GARANTIA` en `db.py` (30 por ahora, por confirmar con el taller).
- **Nombre del taller en pantalla:** `NOMBRE_TALLER` en `ui.py`.
- **Estados y tipos de servicio:** las listas `ESTADOS` y `SERVICIOS` en `db.py`.
- **Usuario y contraseña inicial:** `USUARIO_DEFAULT` y `CONTRASENA_DEFAULT` en `db.py` (por ahora admin y admin12345). La función cambiar_contrasena() permite cambiarla.

## Uso de inteligencia artificial

El **código** de este repositorio (`taller.py`, `db.py`, `ui.py`, `pruebas.py`) se escribió con
ayuda de IA (Claude, de Anthropic) a partir de los requisitos y los diagramas de flujo del
equipo, y el equipo lo revisó y probó. Las correcciones del 9 de diciembre de 2026 en
`app.py` y `cifrado.py` también se hicieron con ayuda de IA. Cada archivo lo indica en su
encabezado.
