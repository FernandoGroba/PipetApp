from enum import Enum


class Estado(Enum):
    """Semáforo de protección de una mascota (sección 5.1)."""

    VERDE = "verde"
    AMARILLO = "amarillo"
    ROJO = "rojo"


# Umbrales en días restantes hasta el vencimiento.
UMBRAL_ROJO = 3
UMBRAL_AMARILLO = 10


def estado_por_dias(dias_restantes: int | None) -> Estado:
    """Sin aplicaciones (None) o con <= 3 días: ROJO. <= 10: AMARILLO."""
    if dias_restantes is None or dias_restantes <= UMBRAL_ROJO:
        return Estado.ROJO
    if dias_restantes <= UMBRAL_AMARILLO:
        return Estado.AMARILLO
    return Estado.VERDE
