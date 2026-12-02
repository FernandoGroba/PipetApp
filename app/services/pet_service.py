from app.services.database import Database
from app.models.mascota import Mascota


class MascotaService:
    def __init__(self):
        self.db = Database()

    def obtener_por_usuario(self, usuario_id):
        conexion = self.db.conectar()
        if not conexion:
            return []
        try:
            cursor = conexion.cursor(dictionary=True)
            sql = "SELECT * FROM mascotas WHERE usuario_id = %s"
            cursor.execute(sql, (usuario_id,))
            filas = cursor.fetchall()
            return [Mascota(**fila) for fila in filas]
        except Exception as e:
            print(f"DEBUG: Error al obtener mascotas -> {e}")
            return []
        finally:
            cursor.close()
            conexion.close()

    def obtener_por_id(self, mascota_id, usuario_id):
        conexion = self.db.conectar()
        if not conexion:
            return None
        try:
            cursor = conexion.cursor(dictionary=True)
            sql = "SELECT * FROM mascotas WHERE id = %s AND usuario_id = %s"
            cursor.execute(sql, (mascota_id, usuario_id))
            fila = cursor.fetchone()
            return Mascota(**fila) if fila else None
        except Exception as e:
            print(f"DEBUG: Error al obtener mascota -> {e}")
            return None
        finally:
            cursor.close()
            conexion.close()

    def registrar(self, usuario_id, nombre, especie, raza, peso, ultima_pipeta):
        conexion = self.db.conectar()
        if not conexion:
            return False
        try:
            cursor = conexion.cursor()
            # Resolvemos especie_id desde el nombre de la especie
            cursor.execute("SELECT id FROM especies WHERE nombre = %s", (especie,))
            especie_row = cursor.fetchone()
            if not especie_row:
                return False
            especie_id = especie_row[0]

            sql = """INSERT INTO mascotas 
                     (usuario_id, especie_id, nombre, raza, peso, ultima_pipeta) 
                     VALUES (%s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql, (usuario_id, especie_id, nombre, raza, peso, ultima_pipeta))
            conexion.commit()
            return True
        except Exception as e:
            print(f"DEBUG: Error al registrar mascota -> {e}")
            return False
        finally:
            cursor.close()
            conexion.close()