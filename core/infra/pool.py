from contextlib import contextmanager
from typing import Iterator

from mysql.connector import pooling
from mysql.connector.connection import MySQLConnection

from core.infra.config import Config


class PoolConexiones:
    """Pool único de conexiones MySQL. Se crea la primera vez que se usa."""

    _pool: pooling.MySQLConnectionPool | None = None

    @classmethod
    def _obtener_pool(cls) -> pooling.MySQLConnectionPool:
        if cls._pool is None:
            cls._pool = pooling.MySQLConnectionPool(
                pool_name="pipetapp",
                pool_size=Config.DB_POOL_SIZE,
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME,
            )
        return cls._pool

    @classmethod
    def obtener(cls) -> MySQLConnection:
        """Devuelve una conexión del pool. Cerrarla la devuelve al pool."""
        return cls._obtener_pool().get_connection()

    @classmethod
    @contextmanager
    def conexion(cls) -> Iterator[MySQLConnection]:
        """`with PoolConexiones.conexion() as cnx:` hace commit al salir
        sin errores y rollback si algo falla."""
        cnx = cls.obtener()
        try:
            yield cnx
            cnx.commit()
        except Exception:
            cnx.rollback()
            raise
        finally:
            cnx.close()
