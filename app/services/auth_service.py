from werkzeug.security import generate_password_hash, check_password_hash
from app.services.database import Database # Asegúrate que el archivo se llame database.py o db_service.py

class UsuarioServices:
    def __init__(self):
        self.db = Database()

    def registrar(self, nombre, email, password):
        conexion = self.db.conectar()
        if not conexion:
            return False
            
        try:
            cursor = conexion.cursor()
            password_hash = generate_password_hash(password)
            # El orden coincide con tu schema.sql: username, email, password_hash
            sql = "INSERT INTO usuarios (username, email, password_hash) VALUES (%s, %s, %s)"    
            cursor.execute(sql, (nombre, email, password_hash))
            conexion.commit() # Indispensable para XAMPP
            return True
        except Exception as e:
            print(f"DEBUG: Error al registrar usuario -> {e}")
            return False
        finally:
            cursor.close()
            conexion.close()

    def login(self, email, password):
        conexion = self.db.conectar()
        if not conexion:
            return None
            
        try:
            # CRÍTICO: dictionary=True permite acceder como usuario['password_hash']
            cursor = conexion.cursor(dictionary=True) 
            sql = "SELECT * FROM usuarios WHERE email = %s"
            cursor.execute(sql, (email,))
            usuario = cursor.fetchone()
            
            # Verificamos si existe el usuario y si el hash coincide
            if usuario and check_password_hash(usuario['password_hash'], password):
                return usuario
                
            return None
        except Exception as e:
            print(f"DEBUG: Error en login -> {e}")
            return None
        finally:
            cursor.close()
            conexion.close()