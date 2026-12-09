# ui.py: cómo se ve el programa en la terminal.
#
# Usa "códigos ANSI": textos especiales como "\033[1m" que la terminal no imprime,
# sino que entiende como órdenes (poner negritas, borrar la pantalla, etc.).
# No necesita instalar nada.
#
# Código escrito con ayuda de IA (Claude, de Anthropic) y revisado por el equipo.

import math
import os
import re
import shutil

NEGRITA, TENUE, NORMAL = "\033[1m", "\033[2m", "\033[0m"
VERDE, ROJO, CIAN, AMARILLO = "\033[32m", "\033[31m", "\033[36m", "\033[33m"

NOMBRE_TALLER = "Taller de reparación"


def iniciar():
    """Cambia a una pantalla aparte (como hacen vim o htop) para no ensuciar la terminal."""
    os.system("")                      # en Windows, activa los códigos ANSI
    print("\033[?1049h", end="")


def terminar():
    """Regresa a la pantalla normal de la terminal."""
    print("\033[?1049l", end="", flush=True)


def ancho():
    return min(shutil.get_terminal_size().columns, 100)


def pantalla(titulo):
    """Borra la pantalla y dibuja el encabezado con el título de la sección."""
    print("\033[H\033[2J", end="")      # cursor arriba a la izquierda + borrar todo
    w = ancho()
    print(f"{NEGRITA}{CIAN}{'━' * w}{NORMAL}")
    print(f"{NEGRITA} 📱 {NOMBRE_TALLER}{NORMAL}{TENUE}  ·  {titulo}{NORMAL}")
    print(f"{CIAN}{'━' * w}{NORMAL}\n")


def ok(texto):
    print(f"\n {VERDE}✔ {texto}{NORMAL}")


def error(texto):
    print(f"\n {ROJO}✘ {texto}{NORMAL}")


def nota(texto):
    print(f" {TENUE}{texto}{NORMAL}")


def pausa():
    input(f"\n {TENUE}Presiona Enter para volver…{NORMAL}")


def pedir(etiqueta, obligatorio=False):
    """Pide un texto. Si es obligatorio, lo vuelve a pedir hasta que no esté vacío."""
    while True:
        valor = input(f" {etiqueta}: ").strip()
        if valor or not obligatorio:
            return valor
        print(f"   {ROJO}Este dato es obligatorio.{NORMAL}")


def pedir_numero(etiqueta, minimo=0.0):
    """Pide una cantidad (por ejemplo $350.50). Repite si no es un número válido."""
    while True:
        valor = input(f" {etiqueta}: $").replace(",", "").strip()
        try:
            numero = float(valor)
            if math.isfinite(numero) and numero >= minimo:   # rechaza "inf" y "nan"
                return round(numero, 2)
        except ValueError:
            pass
        print(f"   {ROJO}Escribe una cantidad válida (mínimo {minimo:g}).{NORMAL}")


def elegir(etiqueta, opciones):
    """Muestra una lista numerada y regresa la opción elegida."""
    print(f" {etiqueta}:")
    for i, op in enumerate(opciones, 1):
        print(f"   {NEGRITA}{i}{NORMAL}  {op}")
    while True:
        valor = input(" > ").strip()
        if valor.isdecimal() and 1 <= int(valor) <= len(opciones):
            return opciones[int(valor) - 1]
        print(f"   {ROJO}Elige un número del 1 al {len(opciones)}.{NORMAL}")


COLOR_ESTADO = {"Recibido": AMARILLO, "En revisión": AMARILLO, "En reparación": CIAN,
                "Listo": VERDE, "Entregado": TENUE}


def estado(texto):
    """Pinta el estado de un color para reconocerlo de un vistazo."""
    return f"{COLOR_ESTADO.get(texto, '')}{texto}{NORMAL}"


def tabla(encabezados, filas):
    """Imprime una tabla con las columnas alineadas."""
    filas = [[str(c) for c in f] for f in filas]
    largo = lambda t: len(_sin_color(t))
    anchos = [max([largo(h)] + [largo(f[i]) for f in filas]) for i, h in enumerate(encabezados)]
    linea = lambda celdas: "  ".join(c + " " * (a - largo(c)) for c, a in zip(celdas, anchos))
    print(f" {TENUE}{linea(encabezados)}{NORMAL}")
    print(f" {TENUE}{'─' * (sum(anchos) + 2 * (len(anchos) - 1))}{NORMAL}")
    for f in filas:
        print(" " + linea(f))


_COLOR = re.compile(r"\033\[[0-9;]*m")   # se compila una sola vez, no en cada celda


def _sin_color(texto):
    return _COLOR.sub("", texto)
