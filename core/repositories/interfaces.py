"""Contratos de acceso a datos. Los servicios dependen de estas interfaces,
nunca de MySQL: así se pueden testear con repositorios en memoria."""

from abc import ABC, abstractmethod

from core.domain import Aplicacion, Mascota, Producto, Usuario


class UsuarioRepository(ABC):
    @abstractmethod
    def guardar(self, usuario: Usuario) -> Usuario:
        """Inserta y devuelve el usuario con id. Lanza EmailDuplicado."""

    @abstractmethod
    def obtener_por_email(self, email: str) -> Usuario | None: ...


class MascotaRepository(ABC):
    @abstractmethod
    def guardar(self, mascota: Mascota) -> Mascota:
        """Inserta y devuelve la mascota con id."""

    @abstractmethod
    def listar_por_usuario(self, usuario_id: int) -> list[Mascota]: ...

    @abstractmethod
    def obtener(self, mascota_id: int, usuario_id: int) -> Mascota | None:
        """Solo devuelve la mascota si pertenece al usuario."""

    @abstractmethod
    def actualizar_peso(self, mascota_id: int, peso: float) -> None: ...


class AplicacionRepository(ABC):
    @abstractmethod
    def guardar(self, aplicacion: Aplicacion) -> Aplicacion: ...

    @abstractmethod
    def listar_por_mascota(self, mascota_id: int) -> list[Aplicacion]: ...

    @abstractmethod
    def listar_por_mascotas(self, mascota_ids: list[int]) -> dict[int, list[Aplicacion]]:
        """Historial de varias mascotas en una sola consulta (evita N+1)."""


class ProductoRepository(ABC):
    @abstractmethod
    def listar_por_especie(self, especie_id: int) -> list[Producto]: ...

    @abstractmethod
    def obtener(self, producto_id: int) -> Producto | None: ...
