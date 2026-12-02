from datetime import date

from core.domain import (
    Aplicacion,
    DatosInvalidos,
    Estado,
    Mascota,
    NoEncontrado,
    PesoFueraDeRango,
)
from core.repositories.interfaces import (
    AplicacionRepository,
    MascotaRepository,
    ProductoRepository,
)


def _a_peso(valor) -> float:
    try:
        return float(valor)
    except (TypeError, ValueError):
        raise DatosInvalidos("El peso debe ser un número") from None


class ServicioMascota:
    def __init__(self, mascotas: MascotaRepository, aplicaciones: AplicacionRepository,
                 productos: ProductoRepository):
        self.mascotas = mascotas
        self.aplicaciones = aplicaciones
        self.productos = productos

    def registrar(self, usuario_id: int, nombre: str, especie_id: int, peso,
                  raza: str | None = None) -> Mascota:
        nombre = (nombre or "").strip()
        if not nombre:
            raise DatosInvalidos("El nombre es obligatorio")
        mascota = Mascota(id=None, usuario_id=usuario_id, especie_id=especie_id,
                          nombre=nombre, peso=0, raza=(raza or "").strip() or None)
        mascota.actualizar_peso(_a_peso(peso))  # reutiliza la validación del dominio
        return self.mascotas.guardar(mascota)

    def listar(self, usuario_id: int) -> list[Mascota]:
        """Mascotas del usuario con su historial cargado (2 consultas en total)."""
        mascotas = self.mascotas.listar_por_usuario(usuario_id)
        historiales = self.aplicaciones.listar_por_mascotas([m.id for m in mascotas])
        for m in mascotas:
            m.historial = historiales.get(m.id, [])
        return mascotas

    def obtener(self, mascota_id: int, usuario_id: int) -> Mascota:
        mascota = self.mascotas.obtener(mascota_id, usuario_id)
        if mascota is None:
            raise NoEncontrado(f"Mascota {mascota_id}")
        mascota.historial = self.aplicaciones.listar_por_mascota(mascota.id)
        return mascota

    def actualizar_peso(self, mascota_id: int, usuario_id: int, nuevo) -> Mascota:
        mascota = self.obtener(mascota_id, usuario_id)
        mascota.actualizar_peso(_a_peso(nuevo))
        self.mascotas.actualizar_peso(mascota.id, mascota.peso)
        return mascota

    def aplicar_pipeta(self, mascota_id: int, usuario_id: int, producto_id: int,
                       hoy: date | None = None) -> Estado:
        """Sección 5.5: valida el peso, guarda el snapshot y devuelve el nuevo estado."""
        mascota = self.obtener(mascota_id, usuario_id)
        producto = self.productos.obtener(producto_id)
        if producto is None:
            raise NoEncontrado(f"Producto {producto_id}")
        if producto.especie_id != mascota.especie_id:
            raise DatosInvalidos("El producto no corresponde a la especie de la mascota")
        if not producto.admite_peso(mascota.peso):
            raise PesoFueraDeRango(
                f"{producto.nombre} es para {producto.peso_min}-{producto.peso_max} kg; "
                f"{mascota.nombre} pesa {mascota.peso} kg"
            )
        hoy = hoy or date.today()
        aplicacion = self.aplicaciones.guardar(Aplicacion.nueva(mascota.id, producto, hoy))
        mascota.historial.append(aplicacion)
        return mascota.estado(hoy)
