# Diagramas de flujo

Los mismos diagramas de la etapa de Planeación, en Mermaid (GitHub y Obsidian los dibujan solos).
Cada diagrama dice qué función del código lo implementa.

## Diagrama general: menú principal (`main()` en `taller.py`)

```mermaid
flowchart TD
    A([Inicio]) --> B[Abrir la base de datos<br/>crear las tablas si no existen]
    B --> C[/Mostrar menú principal/]
    C --> D[/Leer opción/]
    D --> O1{¿Opción = 1?}
    O1 -- Sí --> P1[[Registrar orden<br/>diagrama A]]
    O1 -- No --> O2{¿Opción = 2?}
    O2 -- Sí --> P2[[Consultar orden por folio,<br/>nombre, teléfono o IMEI]]
    O2 -- No --> O3{¿Opción = 3?}
    O3 -- Sí --> P3[[Actualizar el estado]]
    O3 -- No --> O4{¿Opción = 4?}
    O4 -- Sí --> P4[[Registrar pago y<br/>recalcular el saldo]]
    O4 -- No --> O5{¿Opción = 5?}
    O5 -- Sí --> P5[[Entregar equipo y<br/>generar garantía<br/>diagrama B]]
    O5 -- No --> O6{¿Opción = 6?}
    O6 -- Sí --> P6[[Reporte de órdenes pendientes]]
    O6 -- No --> O0{¿Opción = 0?}
    O0 -- No --> X[/Mostrar 'Opción no válida'/]
    P1 & P2 & P3 & P4 & P5 & P6 & X --> C
    O0 -- Sí --> G[Guardar cambios y<br/>cerrar la base de datos]
    G --> F([Fin])
```

## Diagrama A: registrar orden (`opcion_registrar()` en `taller.py`)

```mermaid
flowchart TD
    A([Inicio A]) --> B[/Leer teléfono del cliente/]
    B --> C[Buscar el cliente en la base de datos]
    C --> D{¿El cliente ya<br/>está registrado?}
    D -- Sí --> E[/Mostrar datos del cliente/]
    D -- No --> F[/Leer nombre y correo/]
    F --> G[Guardar cliente nuevo]
    E & G --> H[/Leer datos del equipo: tipo de servicio, artículo,<br/>marca, modelo, IMEI, accesorios, contraseña, observaciones/]
    H --> I{¿Datos obligatorios<br/>completos?}
    I -- No --> J[/Mostrar 'Faltan datos'/] --> H
    I -- Sí --> K[/Leer costo estimado,<br/>anticipo y tipo de anticipo/]
    K --> L{¿Anticipo ≤ costo?}
    L -- No --> M[/Mostrar 'El anticipo no puede<br/>ser mayor al costo'/] --> K
    L -- Sí --> N[saldo = costo − anticipo<br/>folio = último folio + 1<br/>estado = Recibido, fecha = hoy]
    N --> O[Guardar la orden]
    O --> P[/Mostrar e imprimir ticket con folio y saldo/]
    P --> Q([Fin A: volver al menú])
```

## Diagrama B: entregar equipo (`opcion_entregar()` en `taller.py`)

```mermaid
flowchart TD
    A([Inicio B]) --> B[/Leer folio/]
    B --> C[Buscar la orden por folio]
    C --> D{¿Existe la orden?}
    D -- No --> E[/Mostrar 'Folio no encontrado'/]
    D -- Sí --> F{¿Estado = Listo?}
    F -- No --> G[/Mostrar 'El equipo aún no está listo'/]
    F -- Sí --> H[/Mostrar saldo pendiente/]
    H --> I{¿Saldo > 0?}
    I -- Sí --> J[/Leer pago y forma de pago/]
    J --> K[saldo = saldo − pago<br/>guardar el pago]
    K --> I
    I -- No --> L[estado = Entregado, fecha de entrega = hoy<br/>fin de garantía = hoy + días de garantía]
    L --> M[Guardar cambios]
    M --> N[/Mostrar e imprimir nota de entrega con garantía/]
    E & G & N --> Z([Fin B: volver al menú])
```

## Diagrama C: inicio de sesión (`verificar_login()` en `db.py`)

La lógica ya existe en `db.py`; la pantalla de login llegará con la interfaz gráfica.

```mermaid
flowchart TD
    A([Inicio C]) --> B[/Leer usuario y contraseña/]
    B --> C[Buscar el usuario en la tabla usuarios]
    C --> D{¿Existe el usuario?}
    D -- No --> E[/Mostrar 'Usuario o contraseña incorrectos'/]
    D -- Sí --> F[Calcular el hash de lo escrito<br/>con la sal guardada del usuario]
    F --> G{¿El hash es igual<br/>al hash guardado?}
    G -- No --> E
    G -- Sí --> H{¿contrasena_default = 1?}
    H -- Sí --> I[/Avisar que puede cambiar la contraseña/]
    H -- No --> J[Entrar al programa]
    I --> J
    E --> K([Fin C: volver a pedir datos])
    J --> L([Fin C: acceso concedido])
```

## Diagrama D: cambiar contraseña (`cambiar_contrasena()` en `db.py`)

La lógica ya existe en `db.py`; la pantalla llegará con la interfaz gráfica.

```mermaid
flowchart TD
    A([Inicio D]) --> B[/Leer usuario, contraseña actual<br/>y contraseña nueva/]
    B --> C[Verificar el login con la contraseña actual]
    C --> D{¿La actual es correcta?}
    D -- No --> E[/Mostrar 'La contraseña actual es incorrecta'/]
    D -- Sí --> F{¿La nueva tiene 10 o más<br/>caracteres y no está vacía?}
    F -- No --> G[/Mostrar el error de la regla/]
    F -- Sí --> H{¿La nueva es distinta<br/>de la actual?}
    H -- No --> I[/Mostrar 'Debe ser distinta de la actual'/]
    H -- Sí --> J[Crear sal nueva y calcular el hash nuevo]
    J --> K[Guardar hash y sal<br/>contrasena_default = 0]
    K --> L([Fin D: contraseña cambiada])
    E & G & I --> M([Fin D: no se cambió nada])
```

## Diagrama E: configuración (`pantalla_configuracion()` en `app.py`)

La sección Configuración reúne las opciones del programa en pestañas. Por ahora tiene la
pestaña Cuenta; las demás se irán agregando.

```mermaid
flowchart TD
    A([Inicio E]) --> B[/Elegir Configuración en la barra lateral/]
    B --> C[Mostrar las pestañas de configuración]
    C --> D[Pestaña Cuenta: mostrar el usuario actual<br/>y el botón Cambiar contraseña]
    D --> E{¿Presiona<br/>Cambiar contraseña?}
    E -- No --> H([Fin E: volver al menú])
    E -- Sí --> F[[Cambiar contraseña<br/>diagrama D]]
    F --> G[Volver a mostrar Configuración]
    G --> H
```

## Diagrama F: actualizar la base de datos (`migrar()` en `db.py`)

Se ejecuta cada vez que se abre la base de datos, desde `conectar()`. Aplica los cambios
que le faltan sin borrar datos.

```mermaid
flowchart TD
    A([Inicio F]) --> B[Leer la versión guardada en la base<br/>PRAGMA user_version]
    B --> C{¿Hay cambios en MIGRACIONES<br/>con número mayor a la versión?}
    C -- No --> H([Fin F: la base ya está al día])
    C -- Sí --> D[Tomar el siguiente cambio]
    D --> E[Aplicar el cambio y subir la versión<br/>en una sola operación]
    E --> F{¿Salió bien?}
    F -- No --> G[Deshacer el cambio y mostrar el error]
    G --> I([Fin F: se detiene])
    F -- Sí --> C
```

## Diagrama G: obtener la clave de cifrado (`obtener_clave()` en `cifrado.py`)

Se ejecuta la primera vez que el programa necesita cifrar o descifrar un dato.

```mermaid
flowchart TD
    A([Inicio G]) --> B{¿Ya hay una clave<br/>en memoria?}
    B -- Sí --> F[Usar esa clave]
    B -- No --> C{¿Existe el archivo<br/>taller.key?}
    C -- Sí --> D[Leer la clave del archivo]
    C -- No --> E[Crear una clave nueva<br/>y guardarla en taller.key]
    D --> F
    E --> F
    F --> G([Fin G: clave lista])
```