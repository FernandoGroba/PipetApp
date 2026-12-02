from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Usuario:
    id: int | None
    username: str
    email: str
    password_hash: str = field(repr=False)
    creado_en: datetime | None = None
