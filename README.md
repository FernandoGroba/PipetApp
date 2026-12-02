# PipetApp 🐾

App para que dueños de perros y gatos sepan cuándo le toca la próxima pipeta a cada mascota. Registra cada aplicación, calcula cuántos días de protección quedan y muestra un semáforo: verde, amarillo o rojo.

La documentación técnica completa está en [`docs/arquitectura_tecnica.md`](docs/arquitectura_tecnica.md).

## Estado actual

| Parte | Estado |
|---|---|
| `core/`: dominio, servicios, repositorios MySQL | ✅ Hecho y con tests |
| `schema.sql`: base `pipetapp` | ✅ Hecho |
| `api/`: FastAPI | ⏳ Pendiente (carpeta vacía) |
| `mobile/`: Flet | ⏳ Pendiente (carpeta vacía) |
| `landing/`: Flask + formulario de leads | ⏳ Fuera de esta etapa |
| Radar (heap), cola de notificaciones (deque), catálogo por peso (bisect) | ⏳ Pendiente |
| `app/`: app Flask anterior | ⚠️ Obsoleta: usa la columna `ultima_pipeta`, que ya no existe. Se elimina cuando la API la reemplace |

Todavía no hay nada que levantar: `core/` es una librería y la API es el próximo paso.

## Arquitectura

| Componente | Tecnología | Base de datos | Depende de |
|---|---|---|---|
| `core/` | Python puro | Vía repositorios | Ningún framework |
| `api/` | FastAPI | `pipetapp` | `core/` |
| `mobile/` | Flet | Ninguna, solo la API | `api/` por HTTP |
| `landing/` | Flask + Jinja2 | `pipetapp_landing` | Nada del core |

Reglas:
- La app móvil nunca se conecta a MySQL.
- La landing nunca importa `core/`.
- `core/` no importa Flask, FastAPI ni Flet.

### Capas de `core/`

```
core/
├── domain/          Entidades y reglas puras, sin base de datos
│   ├── estado.py        Estado (VERDE / AMARILLO / ROJO) y umbrales
│   ├── mascota.py       Mascota: ultima_aplicacion(), dias_restantes(), estado()
│   ├── aplicacion.py    Aplicacion: snapshot de duración y vencimiento
│   ├── producto.py      Producto: admite_peso()
│   ├── usuario.py
│   └── errores.py       DatosInvalidos, EmailDuplicado, PesoFueraDeRango, ...
├── services/        Casos de uso
│   ├── auth.py          ServicioAuth: registrar, login
│   ├── mascotas.py      ServicioMascota: registrar, listar, actualizar_peso, aplicar_pipeta
│   └── seguridad.py     Hash de contraseñas con bcrypt
├── repositories/
│   ├── interfaces.py    Contratos que usan los servicios
│   └── mysql/           Implementaciones: todo el SQL vive acá
└── infra/
    ├── config.py        Variables de entorno (.env)
    └── pool.py          PoolConexiones (mysql.connector.pooling)
```

Los servicios reciben los repositorios por constructor. En producción se les pasan los de `repositories/mysql/` y en los tests, repositorios en memoria (`tests/fakes.py`).

```python
from core.repositories.mysql import (MySQLMascotaRepository,
    MySQLAplicacionRepository, MySQLProductoRepository)
from core.services import ServicioMascota

servicio = ServicioMascota(MySQLMascotaRepository(),
                           MySQLAplicacionRepository(),
                           MySQLProductoRepository())
estado = servicio.aplicar_pipeta(mascota_id=1, usuario_id=1, producto_id=3)
```

## Modelo de datos

```
usuarios 1──* mascotas *──1 especies 1──* productos
                  │                          │
                  1                          1
                  └──────* aplicaciones *────┘
```

- `aplicaciones.duracion_dias` y `fecha_vencimiento` son un snapshot: si cambia el producto, el historial no se altera.
- La última pipeta no se guarda: sale de `MAX(fecha_aplicacion)`.
- Índices: `usuarios(email)` único, `mascotas(usuario_id)`, `aplicaciones(mascota_id, fecha_aplicacion)`, `productos(especie_id, peso_min, peso_max)`.

### Regla del semáforo

| Días hasta el vencimiento | Estado |
|---|---|
| Sin aplicaciones, o 3 días o menos (incluye vencidas) | 🔴 ROJO |
| De 4 a 10 | 🟡 AMARILLO |
| Más de 10 | 🟢 VERDE |

Se calcula en cada consulta y no se guarda.

## Instalación local

Requisitos: Python 3.10 o superior y MySQL o MariaDB.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Crear un `.env` en la raíz (no se versiona):

```
DB_HOST=127.0.0.1
DB_PORT=3307
DB_USER=root
DB_PASSWORD=
DB_NAME=pipetapp
SECRET_KEY=cambiar-esto
```

Crear la base:

```bash
mysql -u root -p -P 3307 < schema.sql
```

> Si ya tenías la base `pipetapp` con el schema anterior (con `mascotas.ultima_pipeta`), hay que borrarla y crearla de nuevo: `CREATE TABLE IF NOT EXISTS` no modifica tablas existentes.

## Tests

No necesitan MySQL:

```bash
python -m unittest discover -s tests -t .
```

## Próximos endpoints (FastAPI)

| Método | Ruta | Uso |
|---|---|---|
| POST | `/api/auth/login` | Inicio de sesión, devuelve token |
| GET | `/api/mascotas` | Listar mascotas del usuario |
| POST | `/api/mascotas` | Alta de mascota |
| GET | `/api/mascotas/{id}` | Detalle de mascota |
| PUT | `/api/mascotas/{id}/peso` | Actualizar peso |
| POST | `/api/aplicaciones` | Registrar pipeta aplicada |
| GET | `/api/radar?n=5` | Top N mascotas más urgentes |
| GET | `/api/productos?especie=&peso=` | Productos que sirven para ese peso |

Pendiente de definir: el mecanismo del token (JWT u opaco).

## Fuera de alcance (v1)

- Plan Piloto Automático: compra y logística de productos.
- Hogares y familiares (plan Manada).
- Árboles y pilas, hasta que el catálogo lo justifique.
