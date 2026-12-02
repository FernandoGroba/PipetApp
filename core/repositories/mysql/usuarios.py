from dataclasses import replace

from mysql.connector import errorcode
from mysql.connector.errors import IntegrityError

from core.domain import EmailDuplicado, Usuario
from core.infra.pool import PoolConexiones
from core.repositories.interfaces import UsuarioRepository


class MySQLUsuarioRepository(UsuarioRepository):
    def guardar(self, usuario: Usuario) -> Usuario:
        sql = "INSERT INTO usuarios (username, email, password_hash) VALUES (%s, %s, %s)"
        try:
            with PoolConexiones.conexion() as cnx:
                cur = cnx.cursor()
                cur.execute(sql, (usuario.username, usuario.email, usuario.password_hash))
                nuevo_id = cur.lastrowid
                cur.close()
        except IntegrityError as e:
            if e.errno == errorcode.ER_DUP_ENTRY:  # 1062
                raise EmailDuplicado(usuario.email) from e
            raise
        return replace(usuario, id=nuevo_id)

    def obtener_por_email(self, email: str) -> Usuario | None:
        sql = ("SELECT id, username, email, password_hash, creado_en "
               "FROM usuarios WHERE email = %s")
        with PoolConexiones.conexion() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(sql, (email,))
            fila = cur.fetchone()
            cur.close()
        return Usuario(**fila) if fila else None
