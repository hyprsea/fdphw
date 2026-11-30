import customtkinter as ctk

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Taller de reparación")
        self.geometry("1100x650")
        self.minsize(900, 550)

if __name__ == "__main__":
    app = App()
    app.mainloop()