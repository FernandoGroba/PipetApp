from core.domain import Producto
from core.infra.pool import PoolConexiones
from core.repositories.interfaces import ProductoRepository

_COLUMNAS = ("id, especie_id, marca, nombre, principio_activo, "
             "peso_min, peso_max, duracion_dias")


def _a_producto(fila: dict) -> Producto:
    return Producto(**{**fila,
                       "peso_min": float(fila["peso_min"]),
                       "peso_max": float(fila["peso_max"])})


class MySQLProductoRepository(ProductoRepository):
    def listar_por_especie(self, especie_id: int) -> list[Producto]:
        sql = f"SELECT {_COLUMNAS} FROM productos WHERE especie_id = %s ORDER BY peso_min"
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(sql, (especie_id,))
            filas = cur.fetchall()
            cur.close()
        return [_a_producto(f) for f in filas]

    def obtener(self, producto_id: int) -> Producto | None:
        sql = f"SELECT {_COLUMNAS} FROM productos WHERE id = %s"
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(sql, (producto_id,))
            fila = cur.fetchone()
            cur.close()
        return _a_producto(fila) if fila else None
