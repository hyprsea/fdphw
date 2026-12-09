# db.py: todo lo que tiene que ver con la base de datos (SQLite).
#
# Este archivo no dibuja nada en pantalla: solo guarda, busca y valida datos.
# Por eso se puede probar solo (ver pruebas.py).
#
# Código escrito con ayuda de IA (Claude, de Anthropic) y revisado por el equipo.

import hashlib
import hmac
import math
import os
import sqlite3
from datetime import date, timedelta

import cifrado

CARPETA = os.path.dirname(os.path.abspath(__file__))   # la carpeta del programa
RUTA_DB = os.path.join(CARPETA, "taller.db")           # la base siempre queda junto al programa

ESTADOS = ["Recibido", "En revisión", "En reparación", "Listo", "Entregado"]
SERVICIOS = ["Reparación", "Software", "IoT"]
FORMAS_PAGO = ["Efectivo", "Transferencia", "Tarjeta"]
DIAS_GARANTIA = 30   # por confirmar con el taller
USUARIO_DEFAULT = "admin" #usuario por defecto
CONTRASENA_DEFAULT = "admin12345" #contrasena por defecto

# Las cuatro tablas del programa. "IF NOT EXISTS" hace que solo se creen la primera vez.
TABLAS = """
CREATE TABLE IF NOT EXISTS clientes (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre    TEXT NOT NULL,
    telefono  TEXT NOT NULL UNIQUE,
    correo    TEXT
);
CREATE TABLE IF NOT EXISTS ordenes (
    folio            INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente       INTEGER NOT NULL REFERENCES clientes(id),
    tipo_servicio    TEXT NOT NULL,
    articulo         TEXT NOT NULL,
    marca            TEXT NOT NULL,
    modelo           TEXT NOT NULL,
    imei             TEXT,
    accesorios       TEXT,
    contrasena       TEXT,
    observaciones    TEXT,
    costo_estimado   REAL NOT NULL,
    anticipo         REAL NOT NULL,
    tipo_anticipo    TEXT,
    saldo            REAL NOT NULL,
    estado           TEXT NOT NULL,
    fecha_recepcion  TEXT NOT NULL,
    fecha_entrega    TEXT,
    fin_garantia     TEXT
);
CREATE TABLE IF NOT EXISTS pagos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    folio       INTEGER NOT NULL REFERENCES ordenes(folio),
    fecha       TEXT NOT NULL,
    monto       REAL NOT NULL,
    forma_pago  TEXT
);
CREATE TABLE IF NOT EXISTS usuarios (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario                 TEXT NOT NULL UNIQUE,
    contrasena_hash         TEXT NOT NULL,
    sal                     TEXT NOT NULL,
    contrasena_default      INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_ordenes_cliente ON ordenes(id_cliente);
CREATE INDEX IF NOT EXISTS idx_ordenes_estado  ON ordenes(estado);
CREATE INDEX IF NOT EXISTS idx_pagos_folio     ON pagos(folio);
"""


def conectar(ruta=RUTA_DB):
    """Abre el archivo de la base de datos (lo crea si no existe) y crea las tablas."""
    conn = sqlite3.connect(ruta)
    conn.row_factory = sqlite3.Row      # permite leer columnas por nombre: fila["nombre"]
    conn.execute("PRAGMA foreign_keys = ON")   # no deja guardar una orden de un cliente que no existe
    conn.executescript(TABLAS)
    migrar(conn)
    cifrar_contrasenas_viejas(conn)

    total_usuarios = conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
    if total_usuarios == 0:
        crear_usuario(conn, USUARIO_DEFAULT, CONTRASENA_DEFAULT, es_default=True)

    return conn


# ---------------------------------------------------------------- ayudas

def a_numero(valor, nombre):
    """Convierte un texto o número a cantidad con 2 decimales; si no se puede, ValueError en español."""
    try:
        numero = float(str(valor).replace(",", "").replace("$", "").strip())
    except ValueError:
        raise ValueError(f"El {nombre} debe ser un número.") from None
    if not math.isfinite(numero):              # "inf" o "nan" no son cantidades
        raise ValueError(f"El {nombre} debe ser un número.")
    return round(numero, 2)


def a_folio(texto):
    """Regresa el folio como número entero, o None si el texto no es un folio válido."""
    texto = str(texto).strip()
    if texto.isdecimal() and len(texto) <= 9:   # evita números gigantes que SQLite no acepta
        return int(texto)
    return None


# ---------------------------------------------------------------- clientes

def buscar_cliente(conn, telefono):
    """Regresa el cliente con ese teléfono, o None si no está registrado."""
    return conn.execute("SELECT * FROM clientes WHERE telefono = ?", (telefono,)).fetchone()


def crear_cliente(conn, nombre, telefono, correo=""):
    """Guarda un cliente nuevo y regresa su id."""
    if not nombre.strip() or not telefono.strip():
        raise ValueError("El nombre y el teléfono son obligatorios.")
    cur = conn.execute("INSERT INTO clientes (nombre, telefono, correo) VALUES (?, ?, ?)",
                       (nombre.strip(), telefono.strip(), correo.strip()))
    conn.commit()
    return cur.lastrowid


# ---------------------------------------------------------------- órdenes

def crear_orden(conn, id_cliente, datos):
    """Valida los datos de la orden, la guarda y regresa su folio.

    `datos` es un diccionario con las llaves de la tabla ordenes
    (tipo_servicio, articulo, marca, modelo, costo_estimado, anticipo, ...).
    """
    texto = {c: str(datos.get(c) or "").strip() for c in
             ("tipo_servicio", "articulo", "marca", "modelo", "imei", "accesorios",
              "contrasena", "observaciones", "tipo_anticipo")}
    for campo in ("tipo_servicio", "articulo", "marca", "modelo"):
        if not texto[campo]:
            raise ValueError("Faltan datos: " + campo.replace("_", " "))
    if texto["tipo_servicio"] not in SERVICIOS:
        raise ValueError("Tipo de servicio no válido.")
    costo = a_numero(datos.get("costo_estimado"), "costo")
    anticipo = a_numero(datos.get("anticipo"), "anticipo")
    if costo < 0 or anticipo < 0:
        raise ValueError("El costo y el anticipo no pueden ser negativos.")
    if anticipo > costo:
        raise ValueError("El anticipo no puede ser mayor al costo.")

    cur = conn.execute(
        """INSERT INTO ordenes (id_cliente, tipo_servicio, articulo, marca, modelo, imei,
               accesorios, contrasena, observaciones, costo_estimado, anticipo,
               tipo_anticipo, saldo, estado, fecha_recepcion)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (id_cliente, texto["tipo_servicio"], texto["articulo"], texto["marca"],
         texto["modelo"], texto["imei"], texto["accesorios"],
         cifrado.cifrar(texto["contrasena"]),          # la contraseña del equipo se guarda cifrada
         texto["observaciones"], costo, anticipo, texto["tipo_anticipo"],
         round(costo - anticipo, 2), "Recibido", date.today().isoformat()))
    conn.commit()
    return cur.lastrowid


def obtener_orden(conn, folio):
    """Regresa una orden (con los datos de su cliente) o None si el folio no existe.

    Es la única función que regresa la contraseña del equipo ya descifrada.
    """
    fila = conn.execute(
        """SELECT o.*, c.nombre, c.telefono, c.correo
           FROM ordenes o JOIN clientes c ON c.id = o.id_cliente
           WHERE o.folio = ?""", (folio,)).fetchone()
    if fila is None:
        return None
    orden = dict(fila)
    try:
        if cifrado.esta_cifrado(orden["contrasena"]):
            orden["contrasena"] = cifrado.descifrar(orden["contrasena"])
    except ValueError:
        orden["contrasena"] = "(no se pudo descifrar: revisa taller.key)"
    return orden


def buscar_ordenes(conn, texto):
    """Busca por folio (si el texto es un número), nombre, teléfono o IMEI."""
    texto = texto.strip()
    parecido = "%" + texto + "%"
    folio = a_folio(texto) or -1
    return conn.execute(
        """SELECT o.*, c.nombre, c.telefono
           FROM ordenes o JOIN clientes c ON c.id = o.id_cliente
           WHERE o.folio = ? OR c.nombre LIKE ? OR c.telefono LIKE ? OR o.imei LIKE ?
           ORDER BY o.folio DESC""",
        (folio, parecido, parecido, parecido)).fetchall()


def cambiar_estado(conn, folio, estado):
    """Cambia el estado de una orden. "Entregado" solo se pone con entregar()."""
    if estado not in ESTADOS[:-1]:
        raise ValueError("Estado no válido.")
    orden = obtener_orden(conn, folio)
    if orden is None:
        raise ValueError("Folio no encontrado.")
    if orden["estado"] == "Entregado":
        raise ValueError("La orden ya se entregó.")
    conn.execute("UPDATE ordenes SET estado = ? WHERE folio = ?", (estado, folio))
    conn.commit()


def registrar_pago(conn, folio, monto, forma_pago="Efectivo"):
    """Guarda un pago, descuenta el saldo y regresa el saldo nuevo."""
    orden = obtener_orden(conn, folio)
    if orden is None:
        raise ValueError("Folio no encontrado.")
    monto = a_numero(monto, "pago")
    if monto <= 0:
        raise ValueError("El pago debe ser mayor a cero.")
    if monto > orden["saldo"]:
        raise ValueError(f"El pago es mayor al saldo (${orden['saldo']:,.2f}).")
    saldo = round(orden["saldo"] - monto, 2)
    conn.execute("INSERT INTO pagos (folio, fecha, monto, forma_pago) VALUES (?, ?, ?, ?)",
                 (folio, date.today().isoformat(), monto, forma_pago))
    conn.execute("UPDATE ordenes SET saldo = ? WHERE folio = ?", (saldo, folio))
    conn.commit()
    return saldo


def entregar(conn, folio, dias_garantia=DIAS_GARANTIA):
    """Marca la orden como entregada y regresa la fecha de fin de garantía.

    Solo se puede entregar si el estado es "Listo" y el saldo es cero (diagrama B).
    """
    orden = obtener_orden(conn, folio)
    if orden is None:
        raise ValueError("Folio no encontrado.")
    if orden["estado"] != "Listo":
        raise ValueError("El equipo aún no está listo.")
    if orden["saldo"] > 0:
        raise ValueError(f"Falta pagar ${orden['saldo']:,.2f}.")
    hoy = date.today()
    fin = (hoy + timedelta(days=dias_garantia)).isoformat()
    conn.execute("""UPDATE ordenes SET estado = 'Entregado', fecha_entrega = ?,
                    fin_garantia = ? WHERE folio = ?""", (hoy.isoformat(), fin, folio))
    conn.commit()
    return fin


def pendientes(conn):
    """Órdenes que todavía no se entregan, de la más antigua a la más nueva."""
    return conn.execute(
        """SELECT o.*, c.nombre, c.telefono
           FROM ordenes o JOIN clientes c ON c.id = o.id_cliente
           WHERE o.estado != 'Entregado' ORDER BY o.folio""").fetchall()


def resumen(conn):
    """Cuenta en una sola consulta: pendientes, listas para entregar y saldo por cobrar."""
    fila = conn.execute(
        """SELECT COUNT(*)                                 AS pendientes,
                  COALESCE(SUM(estado = 'Listo'), 0)       AS listas,
                  COALESCE(SUM(saldo), 0)                  AS por_cobrar
           FROM ordenes WHERE estado != 'Entregado'""").fetchone()
    return dict(fila)


def cifrar_contrasenas_viejas(conn):
    """Cifra las contraseñas de equipos que se guardaron antes de usar cifrado.py."""
    viejas = conn.execute(
        """SELECT folio, contrasena FROM ordenes
           WHERE contrasena != '' AND contrasena NOT LIKE ?""",
        (cifrado.PREFIJO + "%",)).fetchall()
    if viejas:
        conn.executemany("UPDATE ordenes SET contrasena = ? WHERE folio = ?",
                         [(cifrado.cifrar(f["contrasena"]), f["folio"]) for f in viejas])
        conn.commit()

# ---------------------------------------------------------------- usuarios


ALGORITMO = "sha256"
ITERACIONES = 100_000


def nueva_sal() -> str:
    """Genera una sal aleatoria en formato hexadecimal de 32 caracteres."""
    return os.urandom(16).hex()


def hashear(contrasena: str, sal: str) -> str:
    """Genera el hash PBKDF2-HMAC-SHA256 de una contraseña dada una sal hex."""
    contrasena_en_bytes = contrasena.encode()
    sal_en_bytes = bytes.fromhex(sal)

    hash_bytes = hashlib.pbkdf2_hmac(
        ALGORITMO,
        contrasena_en_bytes,
        sal_en_bytes,
        ITERACIONES,
    )
    return hash_bytes.hex()


def _validar_contrasena(contrasena):
    """Revisa que la contraseña cumpla las reglas; si no, lanza ValueError."""
    if not contrasena.strip():
        raise ValueError("Tienes que colocar una contrasena.")
    if len(contrasena) < 10:
        raise ValueError("La contrasena tiene que tener minimo 10 caracteres.")


def crear_usuario(conn, usuario, contrasena, es_default=False):
    """Crea un nuevo usuario en la base de datos."""
    if not usuario.strip():
        raise ValueError("Tienes que colocar un usuario.")

    _validar_contrasena(contrasena)

    sal = nueva_sal()
    hash_ = hashear(contrasena, sal)

    try:
        cur = conn.execute(
            "INSERT INTO usuarios (usuario, contrasena_hash, sal, contrasena_default) VALUES (?, ?, ?, ?)",
            (usuario.strip(), hash_, sal, int(bool(es_default))),
        )
    except sqlite3.IntegrityError:
        raise ValueError("Ese usuario ya existe.") from None

    conn.commit()
    return cur.lastrowid


def verificar_login(conn, usuario, contrasena):
    """Verifica las credenciales del usuario y devuelve su fila si son válidas."""
    cur = conn.execute(
        "SELECT id, usuario, contrasena_hash, sal, contrasena_default FROM usuarios WHERE usuario = ?",
        (usuario.strip(),),
    )
    fila = cur.fetchone()
    if fila is None:
        return None
    hash_guardado = fila["contrasena_hash"]
    sal = fila["sal"]
    hash_calculado = hashear(contrasena, sal)

    if hmac.compare_digest(hash_calculado, hash_guardado):
        return fila

    return None


def cambiar_contrasena(conn, usuario, actual, nueva):
    """Cambia la contraseña de un usuario si la actual es correcta."""
    fila = verificar_login(conn, usuario, actual)
    if fila is None:
        raise ValueError("La contrasena actual es incorrecta.")

    _validar_contrasena(nueva)
    if nueva == actual:
        raise ValueError("La contrasena nueva debe ser distinta de la actual.")

    sal = nueva_sal()
    hash_ = hashear(nueva, sal)
    conn.execute(
        "UPDATE usuarios SET contrasena_hash = ?, sal = ?, contrasena_default = 0 WHERE id = ?",
        (hash_, sal, fila["id"]),
    )
    conn.commit()


# ---------------------------------------------------------------- migraciones

MIGRACIONES = []


def migrar(conn, migraciones=MIGRACIONES):
    """Aplica los cambios que le faltan a la base de datos, sin borrar nada."""
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    for numero, sql in enumerate(migraciones[version:], start=version + 1):
        try:
            conn.executescript(f"BEGIN;\n{sql}\nPRAGMA user_version = {numero};\nCOMMIT;")
        except sqlite3.Error:
            conn.rollback()
            raise
