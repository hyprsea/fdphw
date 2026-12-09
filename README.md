# Taller: registro de órdenes de servicio

Programa en Python con ventanas para un taller de reparación de celulares. Registra a cada
cliente y cada equipo que llega, le da un **folio**, guarda el **anticipo**, lleva el
**estado** de la reparación y el **saldo**, y al entregar calcula la **garantía** e imprime la
nota. La contraseña de cada equipo se guarda cifrada.

Proyecto final de **Fundamentos de Programación** · Universidad Politécnica de Pachuca ·
Ingeniería en Tecnologías de la Información e Innovación Digital · Grupo TIID0102.

📄 **[Reporte del proyecto final (PDF)](docs/reporte-final.pdf)**: requerimientos, diseño,
40 casos de prueba, 30 pruebas de escritorio con capturas, depuración de pseudocódigos y
resultados antes y después.

![Pantalla de Inicio](docs/img/inicio.png)

## 1. Qué necesitas

**Python 3.10 o más nuevo** y dos bibliotecas que se instalan una sola vez:
`customtkinter` (las ventanas) y `cryptography` (cifra la contraseña de los equipos).
La base de datos (`sqlite3`) viene incluida en Python.

```sh
python3 --version            # en Windows: python --version
pip install -r requirements.txt
```

## 2. Descargar el programa

```sh
git clone https://github.com/hyprsea/fdphw.git
cd fdphw
```

(O descarga el ZIP desde GitHub con el botón **Code → Download ZIP** y descomprímelo.)

## 3. Abrir el programa

```sh
python3 app.py               # en Windows: python app.py
```

Al abrirlo pide usuario y contraseña. La primera vez se crea el usuario `admin` con la
contraseña `admin12345`; un aviso en Inicio te lleva a **Configuración** para cambiarla.
Después de 5 intentos fallidos, el botón Entrar se apaga 30 segundos.

La primera vez también se crean `taller.db` (ahí se guarda todo) y `taller.key` (la clave
que cifra las contraseñas de los equipos), siempre en la carpeta del programa.

## 4. Cómo se usa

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

![Consultar orden](docs/img/consultar.png)

Los tickets de recepción y las notas de entrega se guardan como texto en la carpeta
`tickets/` (por ejemplo `tickets/folio-0001-recepcion.txt`). Ábrelos y mándalos a imprimir.

**Privacidad:** la contraseña del equipo se guarda **cifrada** en `taller.db` y solo aparece
en *Consultar orden*. No sale en los tickets ni en Pendientes.

### Versión de terminal (la primera versión)

`taller.py` hace lo mismo desde la terminal, con un menú numerado, y usa la misma base de
datos. En Windows usa **Windows Terminal** para que se vean los colores.

```sh
python3 taller.py
```

| Opción | Qué hace | Qué te pide |
|---|---|---|
| **1 Registrar orden** | Da de alta un equipo nuevo y genera su folio y su ticket. | Teléfono del cliente (si ya existe, lo reconoce). Si es nuevo: nombre y correo. Luego: tipo de servicio, artículo, marca, modelo, IMEI, accesorios, contraseña, observaciones, costo, anticipo y forma del anticipo. |
| **2 Consultar orden** | Busca una orden y muestra su estado y saldo. | Folio, parte del nombre, teléfono o IMEI. |
| **3 Actualizar estado** | Cambia el estado: Recibido → En revisión → En reparación → Listo. | Folio y nuevo estado. |
| **4 Registrar pago** | Guarda un abono y baja el saldo. | Folio, monto y forma de pago. |
| **5 Entregar equipo** | Entrega el equipo, pone la fecha de garantía e imprime la nota. Solo deja entregar si está **Listo**; si hay saldo, pide el pago antes. | Folio (y pago si debe algo). |
| **6 Órdenes pendientes** | Lista lo que no se ha entregado y el total por cobrar. | Nada. |
| **0 Salir** | Cierra la base de datos y sale. `Ctrl-C` también sale sin perder datos. | Nada. |

## 5. Qué hace cada archivo

| Archivo | Para qué sirve |
|---|---|
| `app.py` | **El programa principal**, con ventanas: login, barra lateral y una pantalla por sección (customtkinter). |
| `db.py` | Todo lo de la base de datos y las reglas (el anticipo no puede ser mayor al costo, no se entrega si debe, etc.). No dibuja nada. |
| `cifrado.py` | Cifra y descifra la contraseña de cada equipo (la usa `db.py`). Guarda la clave en `taller.key`. |
| `taller.py` | La versión de terminal: el menú y una función por cada opción. También escribe los tickets. |
| `ui.py` | Cómo se ve la versión de terminal: encabezado, colores, tablas y las funciones que piden datos. |
| `pruebas.py` | 41 pruebas automáticas de las reglas de `db.py` y `cifrado.py`. |
| `requirements.txt` | Las bibliotecas que hay que instalar. |
| `docs/reporte-final.pdf` | Reporte del proyecto final. |
| `docs/diagramas.md` | Diagramas de flujo del programa en Mermaid. |
| `docs/pruebas.md` | Pseudocódigo, pruebas de escritorio, rastreo de variables y análisis de diagramas. |
| `taller.db`, `taller.key`, `tickets/` | Se crean solos. No se suben a GitHub. |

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

- **Días de garantía:** `DIAS_GARANTIA` en `db.py` (30 días).
- **Estados, tipos de servicio y formas de pago:** las listas `ESTADOS`, `SERVICIOS` y `FORMAS_PAGO` en `db.py`.
- **Usuario y contraseña inicial:** `USUARIO_DEFAULT` y `CONTRASENA_DEFAULT` en `db.py`.
- **Nombre del taller en la terminal:** `NOMBRE_TALLER` en `ui.py`.

## Equipo

| Integrante | Aportación |
|---|---|
| Villegas González Diego Iván | Organización del proyecto, entregas y documentación. |
| Islas Sánchez Luis Enrique | Código: inicio de sesión, contraseñas, versión con ventanas, migraciones y cifrado. |
| Otamendi Villanueva Santiago | Revisiones del código y de los entregables. |
| Pérez Castañeda Diego | Diagramas de flujo. |
| Hernández Galeana Milka Shalltiel | Participó en la lluvia de ideas. No se logró una comunicación efectiva con ella a pesar de intentarlo en repetidas ocasiones. |
| Claude (IA de Anthropic) | Escritura y revisión del código, a partir de los requisitos, el plan y los diagramas del equipo. |

## Uso de inteligencia artificial

El **código** de este repositorio se escribió y revisó con ayuda de IA (Claude, de Anthropic)
a partir de los requisitos y los diagramas de flujo del equipo; el equipo lo revisó y probó.
La planeación y las decisiones del proyecto son del equipo. Cada archivo lo indica en su
encabezado.
