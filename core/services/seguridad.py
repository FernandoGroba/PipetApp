"""Hash de contraseñas con bcrypt (traído de pos-ferreteria-pro).
Cada hash incluye su propia sal: nunca se guarda la contraseña en texto plano."""

import bcrypt


def hashear_password(password_plano: str) -> str:
    return bcrypt.hashpw(password_plano.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_password(password_plano: str, hash_guardado: str) -> bool:
    try:
        return bcrypt.checkpw(password_plano.encode("utf-8"), hash_guardado.encode("utf-8"))
    except (ValueError, TypeError):
        return False  # hash corrupto o con otro formato
