import mysql.connector
from mysql.connector import Error
from app.config import Config

class Database:
    def __init__(self):
        self.config = {
            'host':'127.0.0.1',
            'port': Config.DB_PORT,
            'user':Config.DB_USER,
            'password':Config.DB_PASSWORD,
            'database':Config.DB_NAME,

        }

    def conectar(self):

        try:
            return mysql.connector.connect(**self.config)
        except mysql.connector.Error as e:
            print(f"DEBUG: Error de conexión -> {e}") 
            return None



