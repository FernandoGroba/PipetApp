import unittest
from datetime import date, timedelta

from core.domain import Aplicacion, DatosInvalidos, Estado, Mascota, Producto

HOY = date(2026, 12, 2)
PIPETA_PERRO = Producto(id=1, especie_id=1, marca="Marca", nombre="Pipeta 10-20",
                        principio_activo="Fipronil", peso_min=10, peso_max=20,
                        duracion_dias=30)


def mascota_con_vencimiento(dias_restantes: int) -> Mascota:
    """Mascota cuya última pipeta vence dentro de `dias_restantes` días."""
    aplicada = HOY + timedelta(days=dias_restantes) - timedelta(days=30)
    m = Mascota(id=1, usuario_id=1, especie_id=1, nombre="Toby", peso=15)
    m.historial.append(Aplicacion.nueva(1, PIPETA_PERRO, aplicada))
    return m


class TestEstado(unittest.TestCase):
    def test_sin_aplicaciones_es_rojo(self):
        m = Mascota(id=1, usuario_id=1, especie_id=1, nombre="Toby", peso=15)
        self.assertIsNone(m.dias_restantes(HOY))
        self.assertEqual(m.estado(HOY), Estado.ROJO)

    def test_umbrales(self):
        casos = {-5: Estado.ROJO, 0: Estado.ROJO, 3: Estado.ROJO,
                 4: Estado.AMARILLO, 10: Estado.AMARILLO,
                 11: Estado.VERDE, 30: Estado.VERDE}
        for dias, esperado in casos.items():
            with self.subTest(dias=dias):
                m = mascota_con_vencimiento(dias)
                self.assertEqual(m.dias_restantes(HOY), dias)
                self.assertEqual(m.estado(HOY), esperado)

    def test_usa_la_aplicacion_mas_reciente_aunque_no_sea_la_ultima_cargada(self):
        m = mascota_con_vencimiento(20)
        m.historial.append(Aplicacion.nueva(1, PIPETA_PERRO, HOY - timedelta(days=60)))
        self.assertEqual(m.dias_restantes(HOY), 20)


class TestAplicacion(unittest.TestCase):
    def test_snapshot_de_duracion_y_vencimiento(self):
        a = Aplicacion.nueva(7, PIPETA_PERRO, HOY)
        self.assertEqual(a.duracion_dias, 30)
        self.assertEqual(a.fecha_vencimiento, HOY + timedelta(days=30))


class TestProducto(unittest.TestCase):
    def test_admite_peso_incluye_bordes(self):
        self.assertTrue(PIPETA_PERRO.admite_peso(10))
        self.assertTrue(PIPETA_PERRO.admite_peso(20))
        self.assertFalse(PIPETA_PERRO.admite_peso(9.99))
        self.assertFalse(PIPETA_PERRO.admite_peso(20.01))


class TestPeso(unittest.TestCase):
    def test_peso_invalido(self):
        m = Mascota(id=1, usuario_id=1, especie_id=1, nombre="Toby", peso=15)
        for malo in (0, -3, None):
            with self.subTest(peso=malo), self.assertRaises(DatosInvalidos):
                m.actualizar_peso(malo)
        m.actualizar_peso(16.5)
        self.assertEqual(m.peso, 16.5)


if __name__ == "__main__":
    unittest.main()
