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
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(pady=(20, 10))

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
        ).pack(anchor="w", padx=30, pady=30)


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