from dataclasses import dataclass
from datetime import date, datetime, timedelta

from core.domain.producto import Producto


@dataclass(frozen=True)
class Aplicacion:
    """Una pipeta aplicada. duracion_dias y fecha_vencimiento son un snapshot."""

    id: int | None
    mascota_id: int
    producto_id: int
    fecha_aplicacion: date
    duracion_dias: int
    fecha_vencimiento: date
    registrado_en: datetime | None = None

    @classmethod
    def nueva(cls, mascota_id: int, producto: Producto, fecha: date) -> "Aplicacion":
        return cls(
            id=None,
            mascota_id=mascota_id,
            producto_id=producto.id,
            fecha_aplicacion=fecha,
            duracion_dias=producto.duracion_dias,
            fecha_vencimiento=fecha + timedelta(days=producto.duracion_dias),
        )
