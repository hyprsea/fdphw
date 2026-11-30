# app.py: la versión con ventanas del programa (interfaz gráfica con customtkinter).
#
# Cómo correrlo:   python app.py
# Comparte la base de datos (taller.db) y las reglas de db.py con la versión de terminal

import customtkinter as ctk
import db

SECCIONES = ["Inicio", "Registrar orden", "Consultar orden", "Actualizar estado",
             "Registrar pago", "Entregar equipo", "Pendientes"]

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class Login(ctk.CTk):
    def __init__(self, conn):
        super().__init__()
        self.conn = conn
        self.usuario = None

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
        usuario = self.entrada_usuario.get()
        contrasena = self.entrada_contrasena.get()
        fila = db.verificar_login(self.conn, usuario, contrasena)
        if fila is None:
            self.mensaje_error.configure(text="Usuario o contraseña incorrectos")
            self.entrada_contrasena.delete(0, "end")
        else:
            self.usuario = fila
            self.destroy()


class App(ctk.CTk):
    def __init__(self, conn, usuario):
        super().__init__()
        self.conn = conn
        self.usuario = usuario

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
        for widget in self.contenido.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.contenido,
            text=nombre,
            font=ctk.CTkFont(size=26, weight="bold"),
        ).pack(anchor="w", padx=30, pady=(30, 20))

        if nombre == "Inicio":
            self.pantalla_inicio()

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
        ordenes = db.pendientes(self.conn)
        total_pendientes = len(ordenes)
        total_listas = sum(1 for o in ordenes if o["estado"] == "Listo")
        total_por_cobrar = sum(o["saldo"] for o in ordenes)

        fila_tarjetas = ctk.CTkFrame(self.contenido, fg_color="transparent")
        fila_tarjetas.pack(fill="x", padx=20, pady=(0, 20))
        for c in range(3):
            fila_tarjetas.grid_columnconfigure(c, weight=1)

        self.crear_tarjeta(fila_tarjetas, "Órdenes pendientes", str(total_pendientes), 0)
        self.crear_tarjeta(fila_tarjetas, "Listas para entregar", str(total_listas), 1)
        self.crear_tarjeta(fila_tarjetas, "Saldo por cobrar", f"${total_por_cobrar:,.2f}", 2)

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
                text="Cambiar contraseña",
            ).pack(side="right", padx=20, pady=15)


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