"""Implementaciones MySQL de los repositorios. Todo el SQL vive acá."""

from core.repositories.mysql.aplicaciones import MySQLAplicacionRepository
from core.repositories.mysql.mascotas import MySQLMascotaRepository
from core.repositories.mysql.productos import MySQLProductoRepository
from core.repositories.mysql.usuarios import MySQLUsuarioRepository

__all__ = [
    "MySQLAplicacionRepository", "MySQLMascotaRepository",
    "MySQLProductoRepository", "MySQLUsuarioRepository",
]
