from dataclasses import replace

from core.domain import Aplicacion
from core.infra.pool import PoolConexiones
from core.repositories.interfaces import AplicacionRepository

_COLUMNAS = ("id, mascota_id, producto_id, fecha_aplicacion, duracion_dias, "
             "fecha_vencimiento, registrado_en")


class MySQLAplicacionRepository(AplicacionRepository):
    def guardar(self, aplicacion: Aplicacion) -> Aplicacion:
        sql = ("INSERT INTO aplicaciones (mascota_id, producto_id, fecha_aplicacion, "
               "duracion_dias, fecha_vencimiento) VALUES (%s, %s, %s, %s, %s)")
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor()
            cur.execute(sql, (aplicacion.mascota_id, aplicacion.producto_id,
                              aplicacion.fecha_aplicacion, aplicacion.duracion_dias,
                              aplicacion.fecha_vencimiento))
            nuevo_id = cur.lastrowid
            cur.close()
        return replace(aplicacion, id=nuevo_id)

    def listar_por_mascota(self, mascota_id: int) -> list[Aplicacion]:
        return self.listar_por_mascotas([mascota_id]).get(mascota_id, [])

    def listar_por_mascotas(self, mascota_ids: list[int]) -> dict[int, list[Aplicacion]]:
        if not mascota_ids:
            return {}
        marcadores = ", ".join(["%s"] * len(mascota_ids))
        sql = (f"SELECT {_COLUMNAS} FROM aplicaciones "
               f"WHERE mascota_id IN ({marcadores}) ORDER BY fecha_aplicacion")
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(sql, tuple(mascota_ids))
            filas = cur.fetchall()
            cur.close()
        resultado: dict[int, list[Aplicacion]] = {}
        for fila in filas:
            resultado.setdefault(fila["mascota_id"], []).append(Aplicacion(**fila))
        return resultado
