# pruebas.py: comprueba que las reglas de db.py funcionan.
#
# Cómo correrlas:   python3 pruebas.py
# Usan una base de datos en memoria (":memory:"), así que no tocan taller.db.
#
# Código escrito con ayuda de IA (Claude, de Anthropic) y revisado por el equipo.

import unittest
import db

EQUIPO = {"tipo_servicio": "Reparación", "articulo": "Celular", "marca": "Samsung",
          "modelo": "A54", "imei": "356789104512345", "contrasena": "1234",
          "costo_estimado": 1200, "anticipo": 200, "tipo_anticipo": "Efectivo"}


class PruebasTaller(unittest.TestCase):

    def setUp(self):
        self.conn = db.conectar(":memory:")
        self.cliente = db.crear_cliente(self.conn, "Ana López", "7711234567", "ana@correo.com")

    def test_registrar_orden_calcula_saldo_y_folio(self):
        folio = db.crear_orden(self.conn, self.cliente, EQUIPO)
        orden = db.obtener_orden(self.conn, folio)
        self.assertEqual(folio, 1)
        self.assertEqual(orden["saldo"], 1000)
        self.assertEqual(orden["estado"], "Recibido")

    def test_cliente_se_reutiliza_por_telefono(self):
        self.assertEqual(db.buscar_cliente(self.conn, "7711234567")["id"], self.cliente)
        self.assertIsNone(db.buscar_cliente(self.conn, "0000000000"))

    def test_anticipo_mayor_al_costo_no_se_permite(self):
        with self.assertRaises(ValueError):
            db.crear_orden(self.conn, self.cliente, {**EQUIPO, "anticipo": 5000})

    def test_faltan_datos(self):
        with self.assertRaises(ValueError):
            db.crear_orden(self.conn, self.cliente, {**EQUIPO, "marca": ""})

    def test_buscar_por_folio_nombre_telefono_e_imei(self):
        db.crear_orden(self.conn, self.cliente, EQUIPO)
        for texto in ("1", "ana", "771123", "4512345"):
            self.assertEqual(len(db.buscar_ordenes(self.conn, texto)), 1, texto)
        self.assertEqual(db.buscar_ordenes(self.conn, "Pedro"), [])

    def test_pagos_descuentan_saldo(self):
        folio = db.crear_orden(self.conn, self.cliente, EQUIPO)
        self.assertEqual(db.registrar_pago(self.conn, folio, 400), 600)
        with self.assertRaises(ValueError):
            db.registrar_pago(self.conn, folio, 700)      # más que el saldo

    def test_no_se_entrega_si_no_esta_listo_o_debe(self):
        folio = db.crear_orden(self.conn, self.cliente, EQUIPO)
        with self.assertRaises(ValueError):
            db.entregar(self.conn, folio)                 # aún "Recibido"
        db.cambiar_estado(self.conn, folio, "Listo")
        with self.assertRaises(ValueError):
            db.entregar(self.conn, folio)                 # debe $1,000

    def test_entrega_con_garantia(self):
        folio = db.crear_orden(self.conn, self.cliente, EQUIPO)
        db.cambiar_estado(self.conn, folio, "Listo")
        db.registrar_pago(self.conn, folio, 1000)
        fin = db.entregar(self.conn, folio, dias_garantia=30)
        orden = db.obtener_orden(self.conn, folio)
        self.assertEqual(orden["estado"], "Entregado")
        self.assertEqual(orden["fin_garantia"], fin)
        self.assertEqual(db.pendientes(self.conn), [])

    def test_admin_inicial_existe(self):
        usuario = db.verificar_login(self.conn, "admin", "admin12345")
        self.assertIsNotNone(usuario)
        self.assertEqual(usuario["contrasena_default"], 1)

    def test_login_con_contrasena_mala(self):
        self.assertIsNone(db.verificar_login(self.conn, "admin", "contrasena_incorrecta"))

    def test_login_usuario_inexistente(self):
        self.assertIsNone(db.verificar_login(self.conn, "no_existe", "admin12345"))

    def test_usuario_duplicado(self):
        db.crear_usuario(self.conn, "tecnico1", "clave12345")
        with self.assertRaises(ValueError):
            db.crear_usuario(self.conn, "tecnico1", "otra_clave123")

    def test_contrasena_corta(self):
        with self.assertRaises(ValueError):
            db.crear_usuario(self.conn, "tecnico2", "corta123")

    def test_contrasena_no_se_guarda_en_claro(self):
        db.crear_usuario(self.conn, "tecnico3", "clave12345")
        usuario = db.verificar_login(self.conn, "tecnico3", "clave12345")
        self.assertIsNotNone(usuario)
        self.assertNotEqual(usuario["contrasena_hash"], "clave12345")

    def test_usuario_vacio(self):
        with self.assertRaises(ValueError):
            db.crear_usuario(self.conn, " ", "clave12345")
                  
    def test_cambiar_contrasena(self):
        db.cambiar_contrasena(self.conn, "admin", "admin12345", "nueva_clave123")
        self.assertIsNotNone(db.verificar_login(self.conn, "admin", "nueva_clave123"))
          
    def test_contrasena_vieja_deja_de_funcionar(self):
        db.cambiar_contrasena(self.conn, "admin", "admin12345", "nueva_clave123")
        self.assertIsNone(db.verificar_login(self.conn, "admin", "admin12345"))

    def test_cambiar_contrasena_quita_la_bandera(self):
        db.cambiar_contrasena(self.conn, "admin", "admin12345", "nueva_clave123")
        usuario = db.verificar_login(self.conn, "admin", "nueva_clave123")
        self.assertIsNotNone(usuario)
        self.assertEqual(usuario["contrasena_default"], 0)

    def test_cambiar_con_actual_incorrecta(self):
        with self.assertRaises(ValueError):
            db.cambiar_contrasena(self.conn, "admin", "mala", "nueva_clave123")
        self.assertIsNotNone(db.verificar_login(self.conn, "admin", "admin12345"))

    def test_nueva_contrasena_corta(self):
        with self.assertRaises(ValueError):
            db.cambiar_contrasena(self.conn, "admin", "admin12345", "corta")

    def test_nueva_igual_a_la_actual(self):
        with self.assertRaises(ValueError):
            db.cambiar_contrasena(self.conn, "admin", "admin12345", "admin12345")


if __name__ == "__main__":
    unittest.main(verbosity=2)
