
class Usuario:
    """
    Representa un usuario del sistema.
    Solo datos, sin lógica de base de datos.
    """
    def __init__(self, id, username, email, password_hash, creado_en=None):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.creado_en = creado_en

        def __repr__(self):
            return f'<Usuario {self.username}>'
       

      

