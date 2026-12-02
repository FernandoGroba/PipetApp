"""Repositorios en memoria para testear servicios sin MySQL."""

from dataclasses import replace

from core.domain import Aplicacion, EmailDuplicado, Mascota, Producto, Usuario
from core.repositories.interfaces import (
    AplicacionRepository,
    MascotaRepository,
    ProductoRepository,
    UsuarioRepository,
)


class UsuariosEnMemoria(UsuarioRepository):
    def __init__(self):
        self.filas: dict[int, Usuario] = {}

    def guardar(self, usuario):
        if any(u.email == usuario.email for u in self.filas.values()):
            raise EmailDuplicado(usuario.email)
        nuevo = replace(usuario, id=len(self.filas) + 1)
        self.filas[nuevo.id] = nuevo
        return nuevo

    def obtener_por_email(self, email):
        return next((u for u in self.filas.values() if u.email == email), None)


class MascotasEnMemoria(MascotaRepository):
    def __init__(self):
        self.filas: dict[int, Mascota] = {}

    def guardar(self, mascota):
        nueva = replace(mascota, id=len(self.filas) + 1, historial=[])
        self.filas[nueva.id] = nueva
        return replace(nueva, historial=[])

    def listar_por_usuario(self, usuario_id):
        return [replace(m, historial=[]) for m in self.filas.values()
                if m.usuario_id == usuario_id]

    def obtener(self, mascota_id, usuario_id):
        m = self.filas.get(mascota_id)
        return replace(m, historial=[]) if m and m.usuario_id == usuario_id else None

    def actualizar_peso(self, mascota_id, peso):
        self.filas[mascota_id] = replace(self.filas[mascota_id], peso=peso)


class AplicacionesEnMemoria(AplicacionRepository):
    def __init__(self):
        self.filas: list[Aplicacion] = []

    def guardar(self, aplicacion):
        nueva = replace(aplicacion, id=len(self.filas) + 1)
        self.filas.append(nueva)
        return nueva

    def listar_por_mascota(self, mascota_id):
        return [a for a in self.filas if a.mascota_id == mascota_id]

    def listar_por_mascotas(self, mascota_ids):
        resultado = {}
        for a in self.filas:
            if a.mascota_id in mascota_ids:
                resultado.setdefault(a.mascota_id, []).append(a)
        return resultado


class ProductosEnMemoria(ProductoRepository):
    def __init__(self, productos: list[Producto]):
        self.filas = {p.id: p for p in productos}

    def listar_por_especie(self, especie_id):
        return sorted((p for p in self.filas.values() if p.especie_id == especie_id),
                      key=lambda p: p.peso_min)

    def obtener(self, producto_id):
        return self.filas.get(producto_id)
