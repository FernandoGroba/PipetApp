from dataclasses import replace

from core.domain import Mascota
from core.infra.pool import PoolConexiones
from core.repositories.interfaces import MascotaRepository

_COLUMNAS = "id, usuario_id, especie_id, nombre, raza, peso, creado_en"


def _a_mascota(fila: dict) -> Mascota:
    return Mascota(
        id=fila["id"],
        usuario_id=fila["usuario_id"],
        especie_id=fila["especie_id"],
        nombre=fila["nombre"],
        raza=fila["raza"],
        peso=float(fila["peso"]),  # DECIMAL llega como Decimal
        creado_en=fila["creado_en"],
    )


class MySQLMascotaRepository(MascotaRepository):
    def guardar(self, mascota: Mascota) -> Mascota:
        sql = ("INSERT INTO mascotas (usuario_id, especie_id, nombre, raza, peso) "
               "VALUES (%s, %s, %s, %s, %s)")
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor()
            cur.execute(sql, (mascota.usuario_id, mascota.especie_id,
                              mascota.nombre, mascota.raza, mascota.peso))
            nuevo_id = cur.lastrowid
            cur.close()
        return replace(mascota, id=nuevo_id)

    def listar_por_usuario(self, usuario_id: int) -> list[Mascota]:
        sql = f"SELECT {_COLUMNAS} FROM mascotas WHERE usuario_id = %s ORDER BY nombre"
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(sql, (usuario_id,))
            filas = cur.fetchall()
            cur.close()
        return [_a_mascota(f) for f in filas]

    def obtener(self, mascota_id: int, usuario_id: int) -> Mascota | None:
        sql = f"SELECT {_COLUMNAS} FROM mascotas WHERE id = %s AND usuario_id = %s"
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(sql, (mascota_id, usuario_id))
            fila = cur.fetchone()
            cur.close()
        return _a_mascota(fila) if fila else None

    def actualizar_peso(self, mascota_id: int, peso: float) -> None:
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor()
            cur.execute("UPDATE mascotas SET peso = %s WHERE id = %s", (peso, mascota_id))
            cur.close()
