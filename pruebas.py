# pruebas.py: comprueba que las reglas de db.py y cifrado.py funcionan.
#
# Cómo correrlas:   python3 pruebas.py
# Usan una base de datos en memoria (":memory:") y claves/archivos temporales,
# así que no tocan taller.db ni taller.key.
#
# Código escrito con ayuda de IA (Claude, de Anthropic) y revisado por el equipo.

import os
import sqlite3
import tempfile
import unittest
import cifrado
import db

EQUIPO = {"tipo_servicio": "Reparación", "articulo": "Celular", "marca": "Samsung",
          "modelo": "A54", "imei": "356789104512345", "contrasena": "1234",
          "costo_estimado": 1200, "anticipo": 200, "tipo_anticipo": "Efectivo"}


class PruebasTaller(unittest.TestCase):

    def setUp(self):
        cifrado.usar_clave(cifrado.generar_clave())   # clave temporal: no crea taller.key
        self.conn = db.conectar(":memory:")
        self.cliente = db.crear_cliente(self.conn, "Ana López", "7711234567", "ana@correo.com")

    def tearDown(self):
        self.conn.close()

    def _version_actual(self):
        return self.conn.execute("PRAGMA user_version").fetchone()[0]

    def _columnas_tabla(self, tabla):
        filas = self.conn.execute(f"PRAGMA table_info({tabla})").fetchall()
        return [fila["name"] for fila in filas]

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

    def test_costo_que_no_es_numero_da_mensaje_en_espanol(self):
        with self.assertRaises(ValueError) as error:
            db.crear_orden(self.conn, self.cliente, {**EQUIPO, "costo_estimado": "abc"})
        self.assertIn("debe ser un número", str(error.exception))

    def test_costo_infinito_no_se_permite(self):
        with self.assertRaises(ValueError):
            db.crear_orden(self.conn, self.cliente, {**EQUIPO, "costo_estimado": "inf"})

    def test_tipo_de_servicio_no_valido(self):
        with self.assertRaises(ValueError):
            db.crear_orden(self.conn, self.cliente, {**EQUIPO, "tipo_servicio": "Pintura"})

    def test_orden_de_cliente_inexistente(self):
        with self.assertRaises(sqlite3.IntegrityError):
            db.crear_orden(self.conn, 999, EQUIPO)

    def test_folio_gigante_no_truena(self):
        self.assertIsNone(db.a_folio("99999999999999999999"))
        self.assertIsNone(db.a_folio("²"))
        self.assertEqual(db.a_folio("0001"), 1)
        self.assertEqual(db.buscar_ordenes(self.conn, "99999999999999999999"), [])

    def test_contrasena_del_equipo_se_guarda_cifrada(self):
        folio = db.crear_orden(self.conn, self.cliente, EQUIPO)
        guardada = self.conn.execute("SELECT contrasena FROM ordenes WHERE folio = ?",
                                     (folio,)).fetchone()[0]
        self.assertTrue(cifrado.esta_cifrado(guardada))
        self.assertEqual(db.obtener_orden(self.conn, folio)["contrasena"], "1234")

    def test_contrasenas_viejas_se_cifran(self):
        folio = db.crear_orden(self.conn, self.cliente, EQUIPO)
        self.conn.execute("UPDATE ordenes SET contrasena = '1234' WHERE folio = ?", (folio,))
        db.cifrar_contrasenas_viejas(self.conn)
        guardada = self.conn.execute("SELECT contrasena FROM ordenes").fetchone()[0]
        self.assertTrue(cifrado.esta_cifrado(guardada))
        self.assertEqual(db.obtener_orden(self.conn, folio)["contrasena"], "1234")

    def test_resumen_de_inicio(self):
        uno = db.crear_orden(self.conn, self.cliente, EQUIPO)             # saldo 1000
        dos = db.crear_orden(self.conn, self.cliente, {**EQUIPO, "anticipo": 1200})
        db.cambiar_estado(self.conn, dos, "Listo")
        self.assertEqual(db.resumen(self.conn),
                         {"pendientes": 2, "listas": 1, "por_cobrar": 1000})
        db.entregar(self.conn, dos)
        self.assertEqual(db.resumen(self.conn)["pendientes"], 1)
        self.assertEqual(uno, 1)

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

    def test_migrar_agrega_columna_sin_perder_datos(self):
        db.migrar(self.conn, ["ALTER TABLE clientes ADD COLUMN notas TEXT;"])
        self.assertIn("notas", self._columnas_tabla("clientes"))
        ana = db.buscar_cliente(self.conn, "7711234567")
        self.assertIsNotNone(ana)
        self.assertEqual(ana["nombre"], "Ana López")
        self.assertEqual(ana["correo"], "ana@correo.com")
        self.assertEqual(self._version_actual(), 1)

    def test_migrar_no_se_aplica_dos_veces(self):
        migraciones = ["ALTER TABLE clientes ADD COLUMN notas TEXT;"]
        db.migrar(self.conn, migraciones)
        db.migrar(self.conn, migraciones)
        self.assertEqual(self._columnas_tabla("clientes").count("notas"), 1)
        self.assertEqual(self._version_actual(), 1)

    def test_migrar_solo_aplica_las_que_faltan(self):
        m1 = "ALTER TABLE clientes ADD COLUMN notas TEXT;"
        m2 = "ALTER TABLE clientes ADD COLUMN direccion TEXT;"
        db.migrar(self.conn, [m1])
        self.assertEqual(self._version_actual(), 1)
        db.migrar(self.conn, [m1, m2])
        columnas = self._columnas_tabla("clientes")
        self.assertIn("notas", columnas)
        self.assertIn("direccion", columnas)
        self.assertEqual(self._version_actual(), 2)

    def test_migrar_fallida_no_deja_cambios_a_medias(self):
        migracion_a_medias = [
            "ALTER TABLE clientes ADD COLUMN notas TEXT; ALTER TABLE tabla_inexistente ADD COLUMN extra TEXT;"
        ]
        with self.assertRaises(sqlite3.Error):
            db.migrar(self.conn, migracion_a_medias)
        self.assertNotIn("notas", self._columnas_tabla("clientes"))
        self.assertEqual(self._version_actual(), 0)

    def test_migrar_fallida_conserva_las_anteriores(self):
        migraciones_con_error = [
            "ALTER TABLE clientes ADD COLUMN notas TEXT;",
            "ALTER TABLE tabla_inexistente ADD COLUMN extra TEXT;",
        ]
        with self.assertRaises(sqlite3.Error):
            db.migrar(self.conn, migraciones_con_error)
        self.assertIn("notas", self._columnas_tabla("clientes"))
        self.assertEqual(self._version_actual(), 1)


class PruebasCifrado(unittest.TestCase):

    def setUp(self):
        cifrado.usar_clave(cifrado.generar_clave())

    def test_ida_y_vuelta(self):
        original = "contraseña ñ 1234"
        cifrado_valor = cifrado.cifrar(original)
        self.assertEqual(cifrado.descifrar(cifrado_valor), original)

    def test_mismo_texto_cifra_distinto(self):
        primero = cifrado.cifrar("1234")
        segundo = cifrado.cifrar("1234")
        self.assertNotEqual(primero, segundo)

    def test_lleva_prefijo_y_oculta_el_texto(self):
        resultado = cifrado.cifrar("1234")
        self.assertTrue(resultado.startswith(cifrado.PREFIJO))
        self.assertNotIn("1234", resultado)
        self.assertTrue(cifrado.esta_cifrado(resultado))
        self.assertFalse(cifrado.esta_cifrado("1234"))

    def test_vacio_se_queda_vacio(self):
        self.assertEqual(cifrado.cifrar(""), "")
        self.assertEqual(cifrado.descifrar(""), "")

    def test_clave_equivocada(self):
        secreto = cifrado.cifrar("1234")
        cifrado.usar_clave(cifrado.generar_clave())
        with self.assertRaises(ValueError):
            cifrado.descifrar(secreto)

    def test_texto_sin_cifrar(self):
        with self.assertRaises(ValueError):
            cifrado.descifrar("1234")

    def test_clave_se_guarda_y_se_reutiliza(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "t.key")
            clave1 = cifrado.cargar_clave(ruta)
            clave2 = cifrado.cargar_clave(ruta)
            self.assertTrue(os.path.exists(ruta))
            self.assertEqual(clave1, clave2)


if __name__ == "__main__":
    unittest.main(verbosity=2)