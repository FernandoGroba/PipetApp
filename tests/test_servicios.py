import unittest
from datetime import date

from core.domain import (
    CredencialesInvalidas,
    DatosInvalidos,
    EmailDuplicado,
    Estado,
    NoEncontrado,
    PesoFueraDeRango,
    Producto,
)
from core.services import ServicioAuth, ServicioMascota
from tests.fakes import (
    AplicacionesEnMemoria,
    MascotasEnMemoria,
    ProductosEnMemoria,
    UsuariosEnMemoria,
)

HOY = date(2026, 12, 2)
PERRO, GATO = 1, 2
PRODUCTOS = [
    Producto(1, PERRO, "Marca", "Perro 10-20", "Fipronil", 10, 20, 30),
    Producto(2, GATO, "Marca", "Gato 2-5", "Selamectina", 2, 5, 30),
]


class TestServicioAuth(unittest.TestCase):
    def setUp(self):
        self.repo = UsuariosEnMemoria()
        self.auth = ServicioAuth(self.repo)

    def test_registrar_guarda_hash_y_normaliza_email(self):
        u = self.auth.registrar("fer", "  Fer@Mail.com ", "secreto123")
        self.assertEqual(u.email, "fer@mail.com")
        self.assertNotEqual(u.password_hash, "secreto123")
        self.assertTrue(u.password_hash.startswith("$2"))

    def test_login(self):
        self.auth.registrar("fer", "fer@mail.com", "secreto123")
        self.assertEqual(self.auth.login("FER@mail.com", "secreto123").username, "fer")
        with self.assertRaises(CredencialesInvalidas):
            self.auth.login("fer@mail.com", "otra-cosa")
        with self.assertRaises(CredencialesInvalidas):
            self.auth.login("nadie@mail.com", "secreto123")

    def test_email_duplicado(self):
        self.auth.registrar("fer", "fer@mail.com", "secreto123")
        with self.assertRaises(EmailDuplicado):
            self.auth.registrar("otro", "fer@mail.com", "secreto456")

    def test_validaciones(self):
        for args in (("", "a@b.com", "secreto123"),
                     ("fer", "sin-arroba", "secreto123"),
                     ("fer", "a@b.com", "corta"),
                     ("fer", "a@b.com", "x" * 73)):
            with self.subTest(args=args), self.assertRaises(DatosInvalidos):
                self.auth.registrar(*args)


class TestServicioMascota(unittest.TestCase):
    def setUp(self):
        self.servicio = ServicioMascota(MascotasEnMemoria(), AplicacionesEnMemoria(),
                                        ProductosEnMemoria(PRODUCTOS))
        self.toby = self.servicio.registrar(1, "Toby", PERRO, "15.5", raza="Mestizo")

    def test_registrar_y_listar(self):
        self.servicio.registrar(2, "Michi", GATO, 4)
        mascotas = self.servicio.listar(1)
        self.assertEqual([m.nombre for m in mascotas], ["Toby"])
        self.assertEqual(mascotas[0].peso, 15.5)
        self.assertEqual(mascotas[0].estado(HOY), Estado.ROJO)  # nunca se aplicó

    def test_registrar_valida(self):
        for nombre, peso in (("", 10), ("Rex", "abc"), ("Rex", -1)):
            with self.subTest(nombre=nombre, peso=peso), self.assertRaises(DatosInvalidos):
                self.servicio.registrar(1, nombre, PERRO, peso)

    def test_aplicar_pipeta_deja_verde_y_queda_en_historial(self):
        estado = self.servicio.aplicar_pipeta(self.toby.id, 1, producto_id=1, hoy=HOY)
        self.assertEqual(estado, Estado.VERDE)
        [m] = self.servicio.listar(1)
        self.assertEqual(m.ultima_aplicacion().fecha_aplicacion, HOY)
        self.assertEqual(m.dias_restantes(HOY), 30)

    def test_aplicar_pipeta_peso_fuera_de_rango(self):
        self.servicio.actualizar_peso(self.toby.id, 1, 25)
        with self.assertRaises(PesoFueraDeRango):
            self.servicio.aplicar_pipeta(self.toby.id, 1, producto_id=1, hoy=HOY)

    def test_aplicar_pipeta_de_otra_especie(self):
        with self.assertRaises(DatosInvalidos):
            self.servicio.aplicar_pipeta(self.toby.id, 1, producto_id=2, hoy=HOY)

    def test_no_se_accede_a_mascotas_de_otro_usuario(self):
        with self.assertRaises(NoEncontrado):
            self.servicio.obtener(self.toby.id, usuario_id=99)
        with self.assertRaises(NoEncontrado):
            self.servicio.aplicar_pipeta(self.toby.id, 99, producto_id=1, hoy=HOY)


if __name__ == "__main__":
    unittest.main()
