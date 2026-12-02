class ErrorDominio(Exception):
    """Base de los errores de negocio. La API los traduce a códigos HTTP."""


class DatosInvalidos(ErrorDominio):
    """Datos de entrada incompletos o mal formados (400)."""


class EmailDuplicado(ErrorDominio):
    """Ya existe un usuario con ese email (MySQL 1062)."""


class CredencialesInvalidas(ErrorDominio):
    """Email o contraseña incorrectos (401)."""


class PesoFueraDeRango(ErrorDominio):
    """El producto no admite el peso de la mascota (422)."""


class NoEncontrado(ErrorDominio):
    """El recurso no existe o no pertenece al usuario (404)."""
