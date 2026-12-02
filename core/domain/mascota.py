from dataclasses import dataclass, field
from datetime import date, datetime

from core.domain.aplicacion import Aplicacion
from core.domain.errores import DatosInvalidos
from core.domain.estado import Estado, estado_por_dias


@dataclass
class Mascota:
    id: int | None
    usuario_id: int
    especie_id: int
    nombre: str
    peso: float
    raza: str | None = None
    creado_en: datetime | None = None
    historial: list[Aplicacion] = field(default_factory=list, repr=False)

    def ultima_aplicacion(self) -> Aplicacion | None:
        """Equivale a MAX(fecha_aplicacion): no se guarda en la base."""
        if not self.historial:
            return None
        return max(self.historial, key=lambda a: a.fecha_aplicacion)

    def dias_restantes(self, hoy: date | None = None) -> int | None:
        """Días hasta el vencimiento de la última pipeta. Negativo si venció.
        None si nunca se aplicó ninguna."""
        ultima = self.ultima_aplicacion()
        if ultima is None:
            return None
        return (ultima.fecha_vencimiento - (hoy or date.today())).days

    def estado(self, hoy: date | None = None) -> Estado:
        return estado_por_dias(self.dias_restantes(hoy))

    def actualizar_peso(self, nuevo: float) -> None:
        if nuevo is None or nuevo <= 0:
            raise DatosInvalidos("El peso debe ser un número positivo")
        self.peso = nuevo
