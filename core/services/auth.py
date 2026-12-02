import re

from core.domain import CredencialesInvalidas, DatosInvalidos, Usuario
from core.repositories.interfaces import UsuarioRepository
from core.services.seguridad import hashear_password, verificar_password

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PASSWORD_MIN = 8
# bcrypt solo usa los primeros 72 bytes; más que eso se rechaza para no truncar en silencio.
PASSWORD_MAX_BYTES = 72


class ServicioAuth:
    def __init__(self, usuarios: UsuarioRepository):
        self.usuarios = usuarios

    def registrar(self, username: str, email: str, password: str) -> Usuario:
        username = (username or "").strip()
        email = (email or "").strip().lower()
        password = password or ""
        if not username:
            raise DatosInvalidos("El nombre de usuario es obligatorio")
        if not _EMAIL_RE.match(email):
            raise DatosInvalidos("El email no es válido")
        if len(password) < PASSWORD_MIN:
            raise DatosInvalidos(f"La contraseña debe tener al menos {PASSWORD_MIN} caracteres")
        if len(password.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise DatosInvalidos("La contraseña es demasiado larga")
        usuario = Usuario(id=None, username=username, email=email,
                          password_hash=hashear_password(password))
        return self.usuarios.guardar(usuario)  # puede lanzar EmailDuplicado

    def login(self, email: str, password: str) -> Usuario:
        """Devuelve el usuario si las credenciales son válidas.
        La emisión del token queda en la API (pendiente: JWT u opaco)."""
        usuario = self.usuarios.obtener_por_email((email or "").strip().lower())
        if usuario is None or not verificar_password(password or "", usuario.password_hash):
            raise CredencialesInvalidas()
        return usuario
