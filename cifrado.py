# cifrado.py: cifrado y descifrado simétrico de datos sensibles con Fernet.
#
# Este archivo no usa la base de datos: solo genera, carga y aplica claves
# de cifrado a los valores que se le pasan. db.py lo usa para guardar cifrada
# la contraseña de cada equipo.
#
# Correcciones hechas con ayuda de IA (Claude, de Anthropic).

import os
from cryptography.fernet import Fernet, InvalidToken

# dónde se guarda la clave: junto al programa, sin importar desde qué carpeta se abra
RUTA_CLAVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taller.key")
PREFIJO = "enc1:"           # marca los datos que ya están cifrados
_clave = None               # la clave en uso; se carga la primera vez que hace falta
_fernet = None              # el cifrador listo para usar con esa clave


def generar_clave():
    """Regresa una clave nueva generada para Fernet."""
    return Fernet.generate_key()


def cargar_clave(ruta):
    """Lee la clave desde `ruta` si existe; si no, la genera, la guarda y la regresa."""
    if os.path.exists(ruta):
        with open(ruta, "rb") as archivo:
            return archivo.read().strip()

    clave = generar_clave()
    with open(ruta, "wb") as archivo:
        archivo.write(clave)
    return clave


def usar_clave(clave):
    """Guarda la clave activa en memoria (útil para pruebas con claves temporales)."""
    global _clave, _fernet
    _clave = clave
    _fernet = None          # con otra clave hay que crear otro cifrador


def obtener_clave():
    """Regresa la clave activa; si aún no se ha cargado, la lee desde RUTA_CLAVE."""
    global _clave
    if _clave is None:
        _clave = cargar_clave(RUTA_CLAVE)
    return _clave


def _cifrador():
    """Crea el cifrador Fernet una sola vez y lo reutiliza."""
    global _fernet
    if _fernet is None:
        _fernet = Fernet(obtener_clave())
    return _fernet


def esta_cifrado(valor):
    """Regresa True si `valor` no está vacío y empieza con PREFIJO."""
    return bool(valor) and valor.startswith(PREFIJO)


def cifrar(texto):
    """Cifra `texto` con Fernet y le antepone PREFIJO; regresa '' si está vacío."""
    if not texto:
        return ""
    token = _cifrador().encrypt(texto.encode()).decode()
    return PREFIJO + token


def descifrar(valor):
    """Descifra un valor con PREFIJO usando Fernet; regresa '' si está vacío."""
    if not valor:
        return ""
    if not esta_cifrado(valor):
        raise ValueError("El dato no está cifrado.")

    token_cifrado = valor[len(PREFIJO):]
    try:
        return _cifrador().decrypt(token_cifrado.encode()).decode()
    except InvalidToken:
        raise ValueError("No se pudo descifrar: la clave no coincide.") from None
