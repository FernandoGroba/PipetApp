from dataclasses import dataclass


@dataclass(frozen=True)
class Producto:
    id: int | None
    especie_id: int
    marca: str
    nombre: str
    principio_activo: str
    peso_min: float
    peso_max: float
    duracion_dias: int

    def admite_peso(self, peso: float) -> bool:
        return self.peso_min <= peso <= self.peso_max
