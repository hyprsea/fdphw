# app.py: la versión con ventanas del programa (interfaz gráfica con customtkinter).
#
# Cómo correrlo:   python app.py
# Comparte la base de datos (taller.db) y las reglas de db.py con la versión de terminal
#
# Correcciones (límite de intentos de login, resumen de Inicio en una consulta) y las
# pantallas de órdenes (Registrar, Consultar, Estado, Pago, Entregar y Pendientes) hechas
# con ayuda de IA (Claude, de Anthropic).

import customtkinter as ctk
import db
import taller          # solo para escribir_ticket(): los tickets son iguales en las dos versiones

SECCIONES = ["Inicio", "Registrar orden", "Consultar orden", "Actualizar estado",
             "Registrar pago", "Entregar equipo", "Pendientes", "Configuración"]

MAX_INTENTOS = 5        # intentos fallidos de login antes de esperar
ESPERA_SEGUNDOS = 30    # cuánto se bloquea el botón Entrar después de MAX_INTENTOS

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class Login(ctk.CTk):
    def __init__(self, conn):
        super().__init__()
        self.conn = conn
        self.usuario = None
        self.intentos_fallidos = 0
        self.bloqueado = False

        self.title("Iniciar sesión")
        self.geometry("420x520")
        self.resizable(False, False)

        ctk.CTkLabel(
            self,
            text="Taller de reparación · Proyecto de Fundamentos de Programación",
            text_color=("gray40", "gray60"),
            font=ctk.CTkFont(size=11),
        ).pack(side="bottom", pady=12)

        tarjeta = ctk.CTkFrame(self, corner_radius=14)
        tarjeta.pack(expand=True, padx=30, pady=(30, 10))

        ctk.CTkLabel(
            tarjeta,
            text="Taller de reparación",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).pack(pady=(30, 4), padx=40)

        ctk.CTkLabel(
            tarjeta,
            text="Inicia sesión para continuar",
            text_color=("gray40", "gray60"),
        ).pack(pady=(0, 25))

        self.entrada_usuario = ctk.CTkEntry(
            tarjeta, placeholder_text="Usuario", width=260, height=38
        )
        self.entrada_usuario.pack(pady=(0, 12))

        self.entrada_contrasena = ctk.CTkEntry(
            tarjeta, placeholder_text="Contraseña", show="•", width=260, height=38
        )
        self.entrada_contrasena.pack(pady=(0, 8))

        self.mensaje_error = ctk.CTkLabel(
            tarjeta, text="", text_color="red"
        )
        self.mensaje_error.pack(pady=(0, 8))

        self.boton_entrar = ctk.CTkButton(
            tarjeta, text="Entrar", width=260, height=40, command=self.intentar_login
        )
        self.boton_entrar.pack(pady=(8, 30))

        self.entrada_usuario.bind("<Return>", self.intentar_login)
        self.entrada_contrasena.bind("<Return>", self.intentar_login)

    def intentar_login(self, event=None):
        if self.bloqueado:          # Enter también llama aquí, aunque el botón esté apagado
            return
        usuario = self.entrada_usuario.get()
        contrasena = self.entrada_contrasena.get()
        fila = db.verificar_login(self.conn, usuario, contrasena)
        if fila is not None:
            self.usuario = fila
            self.destroy()
            return

        self.entrada_contrasena.delete(0, "end")
        self.intentos_fallidos += 1
        if self.intentos_fallidos < MAX_INTENTOS:
            self.mensaje_error.configure(text="Usuario o contraseña incorrectos")
        else:
            self.bloquear(ESPERA_SEGUNDOS)

    def bloquear(self, segundos):
        """Después de varios intentos fallidos, espera unos segundos antes de dejar intentar otra vez."""
        if segundos > 0:
            self.bloqueado = True
            self.boton_entrar.configure(state="disabled")
            self.mensaje_error.configure(text=f"Demasiados intentos. Espera {segundos} s")
            self.after(1000, self.bloquear, segundos - 1)
        else:
            self.bloqueado = False
            self.intentos_fallidos = 0
            self.boton_entrar.configure(state="normal")
            self.mensaje_error.configure(text="")


class CambiarContrasena(ctk.CTkToplevel):
    def __init__(self, padre, conn, usuario, al_terminar):
        super().__init__(padre)
        self.conn = conn
        self.usuario = usuario
        self.al_terminar = al_terminar

        self.title("Cambiar contraseña")
        self.geometry("420x440")
        self.resizable(False, False)

        tarjeta = ctk.CTkFrame(self, corner_radius=14)
        tarjeta.pack(expand=True, padx=30, pady=30)

        ctk.CTkLabel(
            tarjeta,
            text="Cambiar contraseña",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(pady=(25, 20), padx=30)

        self.entrada_actual = ctk.CTkEntry(
            tarjeta, placeholder_text="Contraseña actual", show="•", width=260, height=38
        )
        self.entrada_actual.pack(pady=(0, 12))

        self.entrada_nueva = ctk.CTkEntry(
            tarjeta, placeholder_text="Contraseña nueva", show="•", width=260, height=38
        )
        self.entrada_nueva.pack(pady=(0, 12))

        self.entrada_confirmar = ctk.CTkEntry(
            tarjeta, placeholder_text="Confirmar contraseña nueva", show="•", width=260, height=38
        )
        self.entrada_confirmar.pack(pady=(0, 8))

        self.mensaje = ctk.CTkLabel(
            tarjeta, text="", text_color="red", wraplength=280
        )
        self.mensaje.pack(pady=(0, 8))

        ctk.CTkButton(
            tarjeta, text="Guardar", width=260, height=40, command=self.guardar
        ).pack(pady=(8, 25))

        self.grab_set()
        self.after(100, self.lift)

    def guardar(self):
        actual = self.entrada_actual.get()
        nueva = self.entrada_nueva.get()
        confirmar = self.entrada_confirmar.get()

        if nueva != confirmar:
            self.mensaje.configure(text="Las contraseñas nuevas no coinciden")
            return

        try:
            db.cambiar_contrasena(self.conn, self.usuario["usuario"], actual, nueva)
        except ValueError as e:
            self.mensaje.configure(text=str(e))
            return

        self.al_terminar()
        self.destroy()


class App(ctk.CTk):
    def __init__(self, conn, usuario):
        super().__init__()
        self.conn = conn
        self.usuario = usuario
        self.seccion_actual = None

        self.title("Taller de reparación")
        self.geometry("1100x650")
        self.minsize(900, 550)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0, minsize=220)
        self.grid_columnconfigure(1, weight=1)

        self.barra_lateral = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=("gray90", "gray13"),
        )
        self.barra_lateral.grid(row=0, column=0, sticky="ns")

        self.contenido = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=("gray90", "gray15"),
        )
        self.contenido.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            self.barra_lateral,
            text="Taller de reparación",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=(20, 10), padx=10)

        for nombre in SECCIONES:
            ctk.CTkButton(
                self.barra_lateral,
                text=nombre,
                anchor="w",
                command=lambda nombre=nombre: self.mostrar_seccion(nombre),
            ).pack(fill="x", padx=10, pady=3)

        ctk.CTkLabel(
            self.barra_lateral,
            text=f"Le atiende: {usuario['usuario']}",
        ).pack(side="bottom", pady=20)

        self.mostrar_seccion("Inicio")

    def mostrar_seccion(self, nombre):
        self.seccion_actual = nombre

        for widget in self.contenido.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.contenido,
            text=nombre,
            font=ctk.CTkFont(size=26, weight="bold"),
        ).pack(anchor="w", padx=30, pady=(30, 20))

        pantallas = {
            "Inicio": self.pantalla_inicio,
            "Registrar orden": self.pantalla_registrar,
            "Consultar orden": self.pantalla_consultar,
            "Actualizar estado": self.pantalla_estado,
            "Registrar pago": self.pantalla_pago,
            "Entregar equipo": self.pantalla_entregar,
            "Pendientes": self.pantalla_pendientes,
            "Configuración": self.pantalla_configuracion,
        }
        pantallas[nombre]()

    def crear_tarjeta(self, padre, titulo, valor, columna):
        tarjeta = ctk.CTkFrame(padre, corner_radius=12)
        tarjeta.grid(row=0, column=columna, padx=10, sticky="nsew")

        ctk.CTkLabel(
            tarjeta,
            text=titulo,
            text_color=("gray40", "gray60"),
            font=ctk.CTkFont(size=13),
        ).pack(anchor="w", padx=20, pady=(18, 4))

        ctk.CTkLabel(
            tarjeta,
            text=valor,
            text_color=("#1f6aa5", "#3b8ed0"),
            font=ctk.CTkFont(size=34, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(0, 18))

    def pantalla_inicio(self):
        resumen = db.resumen(self.conn)     # una sola consulta cuenta y suma en la base

        fila_tarjetas = ctk.CTkFrame(self.contenido, fg_color="transparent")
        fila_tarjetas.pack(fill="x", padx=20, pady=(0, 20))
        for c in range(3):
            fila_tarjetas.grid_columnconfigure(c, weight=1)

        self.crear_tarjeta(fila_tarjetas, "Órdenes pendientes", str(resumen["pendientes"]), 0)
        self.crear_tarjeta(fila_tarjetas, "Listas para entregar", str(resumen["listas"]), 1)
        self.crear_tarjeta(fila_tarjetas, "Saldo por cobrar", f"${resumen['por_cobrar']:,.2f}", 2)

        if self.usuario["contrasena_default"] == 1:
            aviso = ctk.CTkFrame(
                self.contenido,
                corner_radius=10,
                fg_color=("#fff3cd", "#4d3800"),
            )
            aviso.pack(fill="x", padx=30, pady=10)

            ctk.CTkLabel(
                aviso,
                text="Estás usando la contraseña de fábrica",
                text_color=("#664d03", "#ffda6a"),
                font=ctk.CTkFont(size=14, weight="bold"),
            ).pack(side="left", padx=20, pady=15)

            ctk.CTkButton(
                aviso,
                text="Ir a Configuración",
                command=lambda: self.mostrar_seccion("Configuración"),
            ).pack(side="right", padx=20, pady=15)

    def pantalla_configuracion(self):
        pestanas = ctk.CTkTabview(self.contenido)
        pestanas.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        pestanas.add("Cuenta")

        cuenta = pestanas.tab("Cuenta")

        fila_cuenta = ctk.CTkFrame(cuenta, corner_radius=12)
        fila_cuenta.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            fila_cuenta,
            text=f"Usuario: {self.usuario['usuario']}",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(side="left", padx=20, pady=18)

        ctk.CTkButton(
            fila_cuenta,
            text="Cambiar contraseña",
            command=self.abrir_cambio_contrasena,
        ).pack(side="right", padx=20, pady=18)

    # ---------------------------------------------------------------- ayudas de las pantallas
    # Las pantallas solo dibujan y leen datos; todas las reglas están en db.py.

    def formulario(self, padre=None):
        """Un marco con dos columnas (etiqueta | campo) para acomodar campos."""
        marco = ctk.CTkFrame(padre or self.contenido, corner_radius=12)
        marco.pack(fill="x", padx=30, pady=(0, 15))
        marco.grid_columnconfigure(1, weight=1)
        return marco

    def campo(self, marco, fila, etiqueta, opciones=None, **kwargs):
        """Pone una etiqueta y una caja de texto (o una lista si hay opciones) en la fila dada."""
        ctk.CTkLabel(marco, text=etiqueta, anchor="e").grid(
            row=fila, column=0, sticky="e", padx=(20, 10), pady=6)
        if opciones:
            entrada = ctk.CTkOptionMenu(marco, values=opciones)
        else:
            entrada = ctk.CTkEntry(marco, **kwargs)
        entrada.grid(row=fila, column=1, sticky="ew", padx=(0, 20), pady=6)
        return entrada

    def aviso(self, padre=None):
        """Etiqueta para mensajes de éxito (verde) o error (rojo)."""
        etiqueta = ctk.CTkLabel(padre or self.contenido, text="", wraplength=600, justify="left")
        etiqueta.pack(anchor="w", padx=30, pady=(0, 10))
        return etiqueta

    def decir(self, etiqueta, texto, bien=True):
        etiqueta.configure(text=texto, text_color=("#1e7b34", "#5cd07b") if bien else "red")

    def barra_folio(self, al_encontrar):
        """Caja de folio con botón Buscar. Llama al_encontrar(orden, zona) si el folio existe.

        Regresa la función buscar, para volver a mostrar la orden después de un cambio.
        """
        barra = ctk.CTkFrame(self.contenido, fg_color="transparent")
        barra.pack(fill="x", padx=30, pady=(0, 15))
        entrada = ctk.CTkEntry(barra, placeholder_text="Folio", width=160)
        entrada.pack(side="left")
        zona = ctk.CTkFrame(self.contenido, fg_color="transparent")
        zona.pack(fill="both", expand=True)

        def buscar(event=None, mensaje=""):
            for widget in zona.winfo_children():
                widget.destroy()
            folio = db.a_folio(entrada.get())
            orden = db.obtener_orden(self.conn, folio) if folio is not None else None
            if orden is None:
                self.decir(self.aviso(zona), "Folio no encontrado.", bien=False)
                return
            if mensaje:                 # por ejemplo "Pago guardado" después de guardar
                self.decir(self.aviso(zona), mensaje)
            al_encontrar(orden, zona)

        ctk.CTkButton(barra, text="Buscar", width=100, command=buscar).pack(side="left", padx=10)
        entrada.bind("<Return>", buscar)
        entrada.focus()
        return buscar

    def datos_orden(self, zona, orden, con_contrasena=False):
        """Muestra los datos de una orden. La contraseña del equipo solo en Consultar."""
        marco = self.formulario(zona)
        datos = [
            ("Folio", f"{orden['folio']:04d}"), ("Estado", orden["estado"]),
            ("Cliente", f"{orden['nombre']} · {orden['telefono']}"),
            ("Servicio", orden["tipo_servicio"]),
            ("Equipo", f"{orden['articulo']} {orden['marca']} {orden['modelo']}"),
            ("IMEI", orden["imei"] or "-"), ("Accesorios", orden["accesorios"] or "-"),
        ]
        if con_contrasena:
            datos.append(("Contraseña", orden["contrasena"] or "-"))
        datos += [
            ("Observaciones", orden["observaciones"] or "-"),
            ("Recibido", orden["fecha_recepcion"]),
            ("Costo", f"${orden['costo_estimado']:,.2f}"),
            ("Anticipo", f"${orden['anticipo']:,.2f} ({orden['tipo_anticipo'] or '-'})"),
            ("Saldo", f"${orden['saldo']:,.2f}"),
        ]
        if orden["fin_garantia"]:
            datos.append(("Garantía hasta", orden["fin_garantia"]))
        for fila, (etiqueta, valor) in enumerate(datos):
            ctk.CTkLabel(marco, text=etiqueta, text_color=("gray40", "gray60"), anchor="e").grid(
                row=fila, column=0, sticky="e", padx=(20, 10), pady=2)
            ctk.CTkLabel(marco, text=valor, anchor="w").grid(
                row=fila, column=1, sticky="w", padx=(0, 20), pady=2)

    def tabla(self, padre, encabezados, filas, al_elegir=None):
        """Tabla sencilla con desplazamiento. Si hay al_elegir, cada fila es un botón."""
        marco = ctk.CTkScrollableFrame(padre, corner_radius=12)
        marco.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        for columna, texto in enumerate(encabezados):
            marco.grid_columnconfigure(columna, weight=1)
            ctk.CTkLabel(marco, text=texto, font=ctk.CTkFont(weight="bold"), anchor="w").grid(
                row=0, column=columna, sticky="w", padx=8, pady=(4, 8))
        for numero, fila in enumerate(filas, start=1):
            for columna, valor in enumerate(fila):
                if columna == 0 and al_elegir:
                    ctk.CTkButton(marco, text=valor, width=70,
                                  command=lambda v=valor: al_elegir(v)).grid(
                        row=numero, column=0, sticky="w", padx=8, pady=2)
                else:
                    ctk.CTkLabel(marco, text=valor, anchor="w").grid(
                        row=numero, column=columna, sticky="w", padx=8, pady=2)

    # ---------------------------------------------------------------- Registrar orden (diagrama A)

    def pantalla_registrar(self):
        desplazable = ctk.CTkScrollableFrame(self.contenido, fg_color="transparent")
        desplazable.pack(fill="both", expand=True)

        cliente = self.formulario(desplazable)
        telefono = self.campo(cliente, 0, "Teléfono *")
        nombre = self.campo(cliente, 1, "Nombre *")
        correo = self.campo(cliente, 2, "Correo")
        estado_cliente = ctk.CTkLabel(cliente, text="Escribe el teléfono y presiona Enter.",
                                      text_color=("gray40", "gray60"))
        estado_cliente.grid(row=3, column=1, sticky="w", pady=(0, 8))

        def buscar_cliente(event=None):
            encontrado = db.buscar_cliente(self.conn, telefono.get().strip())
            nombre.delete(0, "end")
            correo.delete(0, "end")
            if encontrado:
                nombre.insert(0, encontrado["nombre"])
                correo.insert(0, encontrado["correo"] or "")
                estado_cliente.configure(text="Cliente registrado.")
            else:
                estado_cliente.configure(text="Cliente nuevo: escribe su nombre y correo.")

        telefono.bind("<Return>", buscar_cliente)
        telefono.bind("<FocusOut>", buscar_cliente)

        equipo = self.formulario(desplazable)
        campos = {
            "tipo_servicio": self.campo(equipo, 0, "Tipo de servicio", opciones=db.SERVICIOS),
            "articulo": self.campo(equipo, 1, "Artículo *", placeholder_text="celular, tablet, bocina…"),
            "marca": self.campo(equipo, 2, "Marca *"),
            "modelo": self.campo(equipo, 3, "Modelo *"),
            "imei": self.campo(equipo, 4, "IMEI"),
            "accesorios": self.campo(equipo, 5, "Accesorios", placeholder_text="funda, cargador…"),
            "contrasena": self.campo(equipo, 6, "Contraseña o patrón"),
            "observaciones": self.campo(equipo, 7, "Observaciones", placeholder_text="falla, golpes…"),
            "costo_estimado": self.campo(equipo, 8, "Costo estimado $ *"),
            "anticipo": self.campo(equipo, 9, "Anticipo $"),
            "tipo_anticipo": self.campo(equipo, 10, "Forma del anticipo", opciones=db.FORMAS_PAGO),
        }
        mensaje = self.aviso(desplazable)

        def guardar():
            datos = {llave: entrada.get() for llave, entrada in campos.items()}
            datos["anticipo"] = datos["anticipo"] or 0
            try:
                # Igual que el diagrama A: si el teléfono ya existe se usa ese cliente,
                # si no, se guarda el cliente nuevo y después la orden.
                existente = db.buscar_cliente(self.conn, telefono.get().strip())
                if existente:
                    id_cliente = existente["id"]
                else:
                    id_cliente = db.crear_cliente(self.conn, nombre.get(), telefono.get(),
                                                  correo.get())
                folio = db.crear_orden(self.conn, id_cliente, datos)
            except ValueError as e:
                self.decir(mensaje, str(e), bien=False)
                return
            ruta, _ = taller.escribir_ticket(db.obtener_orden(self.conn, folio),
                                             "Ticket de recepción", "recepcion")
            self.mostrar_seccion("Registrar orden")      # deja el formulario vacío
            self.decir(self.aviso_registro, f"Orden guardada con folio {folio:04d}. Ticket en {ruta}")

        ctk.CTkButton(desplazable, text="Guardar orden", height=40, command=guardar).pack(
            anchor="w", padx=30, pady=(0, 20))
        self.aviso_registro = mensaje     # para avisar del folio después de limpiar el formulario
        telefono.focus()

    # ---------------------------------------------------------------- Consultar orden

    def pantalla_consultar(self):
        barra = ctk.CTkFrame(self.contenido, fg_color="transparent")
        barra.pack(fill="x", padx=30, pady=(0, 15))
        entrada = ctk.CTkEntry(barra, placeholder_text="Folio, nombre, teléfono o IMEI", width=320)
        entrada.pack(side="left")
        zona = ctk.CTkFrame(self.contenido, fg_color="transparent")
        zona.pack(fill="both", expand=True)

        def limpiar():
            for widget in zona.winfo_children():
                widget.destroy()

        def ver(folio):
            limpiar()
            self.datos_orden(zona, db.obtener_orden(self.conn, int(folio)), con_contrasena=True)

        def buscar(event=None):
            limpiar()
            texto = entrada.get().strip()
            if not texto:
                return
            ordenes = db.buscar_ordenes(self.conn, texto)
            if not ordenes:
                self.decir(self.aviso(zona), "Sin resultados.", bien=False)
            elif len(ordenes) == 1:
                ver(ordenes[0]["folio"])
            else:
                self.decir(self.aviso(zona), "Presiona un folio para ver todos sus datos.")
                self.tabla(zona, ["Folio", "Cliente", "Equipo", "Estado", "Saldo"],
                           [[f"{o['folio']:04d}", o["nombre"], f"{o['marca']} {o['modelo']}",
                             o["estado"], f"${o['saldo']:,.2f}"] for o in ordenes], al_elegir=ver)

        ctk.CTkButton(barra, text="Buscar", width=100, command=buscar).pack(side="left", padx=10)
        entrada.bind("<Return>", buscar)
        entrada.focus()

    # ---------------------------------------------------------------- Actualizar estado

    def pantalla_estado(self):
        def al_encontrar(orden, zona):
            self.datos_orden(zona, orden)
            marco = self.formulario(zona)
            nuevo = self.campo(marco, 0, "Nuevo estado", opciones=db.ESTADOS[:-1])
            if orden["estado"] in db.ESTADOS[:-1]:
                nuevo.set(orden["estado"])
            mensaje = self.aviso(zona)

            def guardar():
                try:
                    db.cambiar_estado(self.conn, orden["folio"], nuevo.get())
                    self.decir(mensaje, f"Folio {orden['folio']:04d}: {nuevo.get()}.")
                except ValueError as e:
                    self.decir(mensaje, str(e), bien=False)

            ctk.CTkButton(marco, text="Guardar estado", command=guardar).grid(
                row=1, column=1, sticky="w", pady=(0, 12))

        self.barra_folio(al_encontrar)

    # ---------------------------------------------------------------- Registrar pago

    def pantalla_pago(self):
        def al_encontrar(orden, zona):
            self.datos_orden(zona, orden)
            mensaje = self.aviso(zona)
            if orden["saldo"] == 0:
                self.decir(mensaje, "Esta orden ya está pagada.")
                return
            marco = self.formulario(zona)
            monto = self.campo(marco, 0, "Monto $")
            forma = self.campo(marco, 1, "Forma de pago", opciones=db.FORMAS_PAGO)

            def guardar():
                try:
                    saldo = db.registrar_pago(self.conn, orden["folio"], monto.get(), forma.get())
                except ValueError as e:
                    self.decir(mensaje, str(e), bien=False)
                    return
                buscar(mensaje=f"Pago guardado. Saldo nuevo: ${saldo:,.2f}")   # con el saldo nuevo

            ctk.CTkButton(marco, text="Guardar pago", command=guardar).grid(
                row=2, column=1, sticky="w", pady=(0, 12))

        buscar = self.barra_folio(al_encontrar)

    # ---------------------------------------------------------------- Entregar equipo (diagrama B)

    def pantalla_entregar(self):
        def al_encontrar(orden, zona):
            self.datos_orden(zona, orden)
            mensaje = self.aviso(zona)
            if orden["estado"] == "Entregado":
                self.decir(mensaje, f"Ya se entregó el {orden['fecha_entrega']}.", bien=False)
                return
            if orden["estado"] != "Listo":
                self.decir(mensaje, f"El equipo aún no está listo (estado: {orden['estado']}).",
                           bien=False)
                return
            marco = self.formulario(zona)
            forma = None
            if orden["saldo"] > 0:
                ctk.CTkLabel(marco, text=f"Antes de entregar hay que cobrar ${orden['saldo']:,.2f}.",
                             anchor="w").grid(row=0, column=0, columnspan=2, sticky="w",
                                              padx=20, pady=(12, 4))
                forma = self.campo(marco, 1, "Forma de pago", opciones=db.FORMAS_PAGO)

            def entregar():
                try:
                    if orden["saldo"] > 0:
                        db.registrar_pago(self.conn, orden["folio"], orden["saldo"], forma.get())
                    fin = db.entregar(self.conn, orden["folio"])
                except ValueError as e:
                    self.decir(mensaje, str(e), bien=False)
                    return
                entregada = db.obtener_orden(self.conn, orden["folio"])
                ruta, _ = taller.escribir_ticket(
                    entregada, "Nota de entrega", "entrega",
                    [f"Entregado:  {entregada['fecha_entrega']}", f"Garantía:   hasta el {fin}"])
                buscar(mensaje=f"Equipo entregado. Garantía hasta el {fin}. Nota en {ruta}")

            texto = "Cobrar y entregar" if orden["saldo"] > 0 else "Entregar"
            ctk.CTkButton(marco, text=texto, command=entregar).grid(
                row=2, column=1, sticky="w", pady=12)

        buscar = self.barra_folio(al_encontrar)

    # ---------------------------------------------------------------- Pendientes

    def pantalla_pendientes(self):
        ordenes = db.pendientes(self.conn)
        if not ordenes:
            self.decir(self.aviso(), "No hay órdenes pendientes.")
            return
        resumen = db.resumen(self.conn)
        self.decir(self.aviso(), f"{resumen['pendientes']} pendientes · saldo por cobrar "
                                 f"${resumen['por_cobrar']:,.2f}")
        self.tabla(self.contenido,
                   ["Folio", "Recibido", "Cliente", "Teléfono", "Equipo", "Estado", "Saldo"],
                   [[f"{o['folio']:04d}", o["fecha_recepcion"], o["nombre"], o["telefono"],
                     f"{o['marca']} {o['modelo']}", o["estado"], f"${o['saldo']:,.2f}"]
                    for o in ordenes])

    def abrir_cambio_contrasena(self):
        CambiarContrasena(self, self.conn, self.usuario, self.despues_de_cambiar)

    def despues_de_cambiar(self):
        self.usuario = self.conn.execute(
            "SELECT * FROM usuarios WHERE id = ?", (self.usuario["id"],)
        ).fetchone()
        self.mostrar_seccion(self.seccion_actual)


if __name__ == "__main__":
    conn = db.conectar()
    try:
        login = Login(conn)
        login.mainloop()
        if login.usuario is not None:
            app = App(conn, login.usuario)
            app.mainloop()
    finally:
        conn.close()