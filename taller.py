#!/usr/bin/env python3
# taller.py: el programa principal. Aquí está el menú y lo que hace cada opción.
#
# Cómo correrlo:   python3 taller.py
#
# Este archivo sigue el diagrama de flujo de la Planeación:
#   main()                -> diagrama general (menú que se repite hasta elegir 0)
#   opcion_registrar()    -> diagrama A (registrar orden)
#   opcion_entregar()     -> diagrama B (entregar equipo)
#
# Código escrito con ayuda de IA (Claude, de Anthropic) y revisado por el equipo.

import os
import db
import ui

CARPETA_TICKETS = os.path.join(db.CARPETA, "tickets")   # junto al programa


# ---------------------------------------------------------------- tickets

def escribir_ticket(orden, titulo, tipo, extra=()):
    """Escribe el ticket en tickets/folio-0001-recepcion.txt y regresa (ruta, líneas).

    No imprime nada, así que también lo usa app.py. La contraseña del equipo NO se incluye.
    """
    lineas = [
        "TALLER DE REPARACIÓN",
        titulo.upper(),
        "-" * 32,
        f"Folio:      {orden['folio']:04d}",
        f"Fecha:      {orden['fecha_recepcion']}",
        f"Cliente:    {orden['nombre']}",
        f"Teléfono:   {orden['telefono']}",
        f"Servicio:   {orden['tipo_servicio']}",
        f"Equipo:     {orden['articulo']} {orden['marca']} {orden['modelo']}",
        f"IMEI:       {orden['imei'] or '-'}",
        f"Accesorios: {orden['accesorios'] or '-'}",
        "-" * 32,
        f"Costo:      ${orden['costo_estimado']:,.2f}",
        f"Anticipo:   ${orden['anticipo']:,.2f}",
        f"Saldo:      ${orden['saldo']:,.2f}",
        *extra,
        "-" * 32,
        "Conserve este ticket para recoger su equipo." if tipo == "recepcion"
        else "Conserve esta nota para hacer válida su garantía.",
    ]
    os.makedirs(CARPETA_TICKETS, exist_ok=True)
    nombre = f"folio-{orden['folio']:04d}-{tipo}.txt"
    ruta = os.path.join(CARPETA_TICKETS, nombre)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    return ruta, lineas


def guardar_ticket(orden, titulo, tipo, extra=()):
    """Escribe el ticket y lo muestra en la terminal."""
    ruta, lineas = escribir_ticket(orden, titulo, tipo, extra)
    print()
    for linea in lineas:
        print("   " + linea)
    ui.nota(f"\n Ticket guardado en {ruta} (ábrelo para imprimirlo).")


def mostrar_orden(orden):
    """Muestra todos los datos de una orden, incluida la contraseña (solo aquí)."""
    datos = [
        ("Folio", f"{orden['folio']:04d}"), ("Estado", ui.estado(orden["estado"])),
        ("Cliente", orden["nombre"]), ("Teléfono", orden["telefono"]),
        ("Servicio", orden["tipo_servicio"]),
        ("Equipo", f"{orden['articulo']} {orden['marca']} {orden['modelo']}"),
        ("IMEI", orden["imei"] or "-"), ("Accesorios", orden["accesorios"] or "-"),
        ("Contraseña", orden["contrasena"] or "-"),
        ("Observaciones", orden["observaciones"] or "-"),
        ("Recibido", orden["fecha_recepcion"]),
        ("Costo", f"${orden['costo_estimado']:,.2f}"),
        ("Anticipo", f"${orden['anticipo']:,.2f} ({orden['tipo_anticipo'] or '-'})"),
        ("Saldo", f"${orden['saldo']:,.2f}"),
    ]
    if orden["fin_garantia"]:
        datos.append(("Garantía hasta", orden["fin_garantia"]))
    for etiqueta, valor in datos:
        print(f" {ui.TENUE}{etiqueta:>14}{ui.NORMAL}  {valor}")


def pedir_folio():
    """Pide un folio y regresa la orden, o None si no existe (con su mensaje)."""
    texto = ui.pedir("Folio", obligatorio=True)
    folio = db.a_folio(texto)
    orden = db.obtener_orden(CONN, folio) if folio is not None else None
    if orden is None:
        ui.error("Folio no encontrado.")
    return orden


# ---------------------------------------------------------------- opciones del menú

def opcion_registrar():
    """1. Registrar orden (diagrama A)."""
    ui.pantalla("Registrar orden")
    telefono = ui.pedir("Teléfono del cliente", obligatorio=True)
    cliente = db.buscar_cliente(CONN, telefono)
    if cliente:
        ui.ok(f"Cliente registrado: {cliente['nombre']}  {cliente['correo'] or ''}")
        id_cliente = cliente["id"]
    else:
        ui.nota("Cliente nuevo.")
        nombre = ui.pedir("Nombre", obligatorio=True)
        correo = ui.pedir("Correo (opcional)")
        id_cliente = db.crear_cliente(CONN, nombre, telefono, correo)

    print()
    datos = {"tipo_servicio": ui.elegir("Tipo de servicio", db.SERVICIOS)}
    datos["articulo"] = ui.pedir("Artículo (celular, tablet, bocina…)", obligatorio=True)
    datos["marca"] = ui.pedir("Marca", obligatorio=True)
    datos["modelo"] = ui.pedir("Modelo", obligatorio=True)
    datos["imei"] = ui.pedir("IMEI (opcional)")
    datos["accesorios"] = ui.pedir("Accesorios (funda, cargador…)")
    datos["contrasena"] = ui.pedir("Contraseña o patrón del equipo")
    datos["observaciones"] = ui.pedir("Observaciones (falla, golpes…)")
    while True:
        datos["costo_estimado"] = ui.pedir_numero("Costo estimado")
        datos["anticipo"] = ui.pedir_numero("Anticipo")
        if datos["anticipo"] <= datos["costo_estimado"]:
            break
        ui.error("El anticipo no puede ser mayor al costo. Vuelve a escribirlos.")
    datos["tipo_anticipo"] = ui.elegir("Forma del anticipo", db.FORMAS_PAGO)

    try:
        folio = db.crear_orden(CONN, id_cliente, datos)
    except ValueError as e:
        ui.error(str(e))
        return ui.pausa()
    ui.ok(f"Orden guardada con folio {folio:04d}.")
    guardar_ticket(db.obtener_orden(CONN, folio), "Ticket de recepción", "recepcion")
    ui.pausa()


def opcion_consultar():
    """2. Consultar orden por folio, nombre, teléfono o IMEI."""
    ui.pantalla("Consultar orden")
    texto = ui.pedir("Folio, nombre, teléfono o IMEI", obligatorio=True)
    ordenes = db.buscar_ordenes(CONN, texto)
    if not ordenes:
        ui.error("Sin resultados.")
    elif len(ordenes) == 1:
        print()
        mostrar_orden(db.obtener_orden(CONN, ordenes[0]["folio"]))   # trae la contraseña descifrada
    else:
        print()
        ui.tabla(["Folio", "Cliente", "Equipo", "Estado", "Saldo"],
                 [[f"{o['folio']:04d}", o["nombre"], f"{o['marca']} {o['modelo']}",
                   ui.estado(o["estado"]), f"${o['saldo']:,.2f}"] for o in ordenes])
        ui.nota("\n Escribe el folio en esta misma opción para ver todos los datos.")
    ui.pausa()


def opcion_estado():
    """3. Actualizar el estado de la orden."""
    ui.pantalla("Actualizar estado")
    orden = pedir_folio()
    if orden:
        print(f"\n Estado actual: {ui.estado(orden['estado'])}\n")
        nuevo = ui.elegir("Nuevo estado", db.ESTADOS[:-1])
        try:
            db.cambiar_estado(CONN, orden["folio"], nuevo)
            ui.ok(f"Folio {orden['folio']:04d}: {nuevo}.")
        except ValueError as e:
            ui.error(str(e))
    ui.pausa()


def opcion_pago():
    """4. Registrar pago y recalcular el saldo."""
    ui.pantalla("Registrar pago")
    orden = pedir_folio()
    if orden:
        print(f"\n Saldo pendiente: ${orden['saldo']:,.2f}\n")
        if orden["saldo"] == 0:
            ui.ok("Esta orden ya está pagada.")
        else:
            monto = ui.pedir_numero("Monto del pago", minimo=0.01)
            forma = ui.elegir("Forma de pago", db.FORMAS_PAGO)
            try:
                saldo = db.registrar_pago(CONN, orden["folio"], monto, forma)
                ui.ok(f"Pago guardado. Saldo nuevo: ${saldo:,.2f}")
            except ValueError as e:
                ui.error(str(e))
    ui.pausa()


def opcion_entregar():
    """5. Entregar equipo y generar garantía (diagrama B)."""
    ui.pantalla("Entregar equipo")
    orden = pedir_folio()
    if orden is None:
        return ui.pausa()
    if orden["estado"] != "Listo":
        ui.error(f"El equipo aún no está listo (estado: {orden['estado']}).")
        return ui.pausa()
    # Mientras haya saldo, se piden pagos (ciclo del diagrama B)
    while orden["saldo"] > 0:
        print(f"\n Saldo pendiente: ${orden['saldo']:,.2f}")
        monto = ui.pedir_numero("Pago", minimo=0.01)
        if monto > orden["saldo"]:
            ui.error("El pago es mayor al saldo.")
            continue
        forma = ui.elegir("Forma de pago", db.FORMAS_PAGO)
        try:
            db.registrar_pago(CONN, orden["folio"], monto, forma)
        except ValueError as e:
            ui.error(str(e))
        orden = db.obtener_orden(CONN, orden["folio"])
    try:
        fin = db.entregar(CONN, orden["folio"])
    except ValueError as e:
        ui.error(str(e))
        return ui.pausa()
    ui.ok(f"Equipo entregado. Garantía hasta el {fin}.")
    entregada = db.obtener_orden(CONN, orden["folio"])
    guardar_ticket(entregada, "Nota de entrega", "entrega",
                   [f"Entregado:  {entregada['fecha_entrega']}",
                    f"Garantía:   hasta el {fin}"])
    ui.pausa()


def opcion_pendientes():
    """6. Mostrar reporte de órdenes pendientes (sin contraseñas)."""
    ui.pantalla("Órdenes pendientes")
    ordenes = db.pendientes(CONN)
    if not ordenes:
        ui.ok("No hay órdenes pendientes.")
    else:
        ui.tabla(["Folio", "Recibido", "Cliente", "Teléfono", "Equipo", "Estado", "Saldo"],
                 [[f"{o['folio']:04d}", o["fecha_recepcion"], o["nombre"], o["telefono"],
                   f"{o['marca']} {o['modelo']}", ui.estado(o["estado"]),
                   f"${o['saldo']:,.2f}"] for o in ordenes])
        total = sum(o["saldo"] for o in ordenes)
        print(f"\n {len(ordenes)} pendientes · saldo por cobrar ${total:,.2f}")
    ui.pausa()


# ---------------------------------------------------------------- menú principal

MENU = {
    "1": ("Registrar orden", opcion_registrar),
    "2": ("Consultar orden", opcion_consultar),
    "3": ("Actualizar estado", opcion_estado),
    "4": ("Registrar pago", opcion_pago),
    "5": ("Entregar equipo", opcion_entregar),
    "6": ("Órdenes pendientes", opcion_pendientes),
    "0": ("Salir", None),
}


def main():
    """Diagrama general: abre la base de datos y repite el menú hasta elegir 0."""
    global CONN
    CONN = db.conectar()
    ui.iniciar()
    try:
        while True:
            ui.pantalla("Menú principal")
            for tecla, (texto, _) in MENU.items():
                print(f"   {ui.NEGRITA}{tecla}{ui.NORMAL}  {texto}")
            # solo cuenta en SQL, sin traer todas las órdenes
            print(f"\n {ui.TENUE}{db.resumen(CONN)['pendientes']} órdenes pendientes{ui.NORMAL}")
            opcion = input("\n Elige una opción: ").strip()
            if opcion == "0":
                break
            if opcion in MENU:
                MENU[opcion][1]()
            else:
                ui.error("Opción no válida.")
                ui.pausa()
    except (KeyboardInterrupt, EOFError):
        pass                          # Ctrl-C también cierra el programa sin errores
    finally:
        CONN.close()                  # guardar cambios y cerrar la base de datos
        ui.terminar()
    print(f"Datos guardados en {db.RUTA_DB}. ¡Hasta luego!")


if __name__ == "__main__":
    main()
