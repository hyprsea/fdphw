# app.py: la versión con ventanas del programa (interfaz gráfica con customtkinter).
#
# Cómo correrlo:   python app.py
# Comparte la base de datos (taller.db) y las reglas de db.py con la versión de terminal
#
# Correcciones (límite de intentos de login, resumen de Inicio en una consulta) hechas
# con ayuda de IA (Claude, de Anthropic).

import customtkinter as ctk
import db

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

        if nombre == "Inicio":
            self.pantalla_inicio()
        elif nombre == "Configuración":
            self.pantalla_configuracion()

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