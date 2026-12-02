# PipetApp: Documentación técnica

## 1. Componentes

| Componente | Tecnología | Base de datos | Depende de |
|---|---|---|---|
| `landing/` | Flask + Jinja2 | `pipetapp_landing` | Nada del core |
| `api/` | FastAPI | `pipetapp` | `core/` |
| `mobile/` | Flet | Ninguna (solo API) | `api/` por HTTP |
| `core/` | Python puro | Vía repositorios | Nada de frameworks |

Reglas:
- La app móvil nunca se conecta a MySQL.
- La landing nunca importa `core/`.
- `core/` no importa Flask, FastAPI ni Flet.

## 2. Estructura de carpetas

```
pipetapp/
├── core/
│   ├── domain/            # entidades, Estado, RadarProteccion, ColaNotificaciones
│   ├── services/          # casos de uso: auth, mascotas, alertas
│   ├── repositories/      # SQL detrás de interfaces
│   └── infra/             # PoolConexiones, config
├── api/                   # FastAPI: rutas JSON para Flet
├── mobile/                # Flet: app del celular
├── landing/               # Flask: web pública y formulario de leads
│   └── templates/
├── schema.sql             # base pipetapp
├── landing/schema_landing.sql   # base pipetapp_landing
├── docs/
│   ├── arquitectura.md
│   └── arquitectura_tecnica.md
└── requirements.txt
```

## 3. Modelo de datos

### 3.1 ER: base `pipetapp` (app)

```mermaid
erDiagram
  USUARIOS ||--o{ MASCOTAS : posee
  ESPECIES ||--o{ MASCOTAS : clasifica
  ESPECIES ||--o{ PRODUCTOS : aplica_a
  MASCOTAS ||--o{ APLICACIONES : recibe
  PRODUCTOS ||--o{ APLICACIONES : usa

  USUARIOS {
    int id PK
    varchar username
    varchar email UK
    varchar password_hash
    datetime creado_en
  }
  ESPECIES {
    tinyint id PK
    varchar nombre UK
  }
  PRODUCTOS {
    int id PK
    tinyint especie_id FK
    varchar marca
    varchar nombre
    varchar principio_activo
    decimal peso_min
    decimal peso_max
    smallint duracion_dias
  }
  MASCOTAS {
    int id PK
    int usuario_id FK
    tinyint especie_id FK
    varchar nombre
    varchar raza
    decimal peso
    datetime creado_en
  }
  APLICACIONES {
    int id PK
    int mascota_id FK
    int producto_id FK
    date fecha_aplicacion
    smallint duracion_dias
    date fecha_vencimiento
    datetime registrado_en
  }
```

Notas:
- `duracion_dias` y `fecha_vencimiento` en `aplicaciones` son un snapshot. Si el producto cambia, el historial no se altera.
- `ultima_pipeta` no se guarda. Se obtiene con `MAX(fecha_aplicacion)`.
- Índices: `usuarios(email)` UK, `mascotas(usuario_id)`, `aplicaciones(mascota_id, fecha_aplicacion)`, `productos(especie_id, peso_min, peso_max)`.

### 3.2 ER: base `pipetapp_landing`

```mermaid
erDiagram
  LEADS {
    int id PK
    varchar nombre
    varchar email UK
    varchar origen
    datetime creado_en
  }
```

## 4. Clases

```mermaid
classDiagram
  class Estado {
    <<enumeration>>
    VERDE
    AMARILLO
    ROJO
  }
  class Producto {
    +int id
    +str marca
    +str principio_activo
    +float peso_min
    +float peso_max
    +int duracion_dias
    +admite_peso(peso) bool
  }
  class Aplicacion {
    +int id
    +date fecha_aplicacion
    +int duracion_dias
    +date fecha_vencimiento
  }
  class Mascota {
    +int id
    +str nombre
    +float peso
    +ultima_aplicacion() Aplicacion
    +dias_restantes() int
    +estado() Estado
    +actualizar_peso(nuevo) void
  }
  class RadarProteccion {
    -list heap
    +agregar(mascota) void
    +top(n) list
  }
  class ColaNotificaciones {
    -deque cola
    +encolar(alerta) void
    +desencolar() Alerta
  }
  class Alerta {
    +int mascota_id
    +Estado nivel
    +int intentos
  }
  class CatalogoProductos {
    -dict indice_por_especie
    +buscar_por_peso(especie, peso) list
  }
  class ServicioMascota {
    +registrar(usuario, datos) bool
    +listar(usuario) list
    +aplicar_pipeta(mascota, producto) void
  }
  class ServicioAlertas {
    +evaluar(mascotas) void
    +procesar() void
  }
  class MascotaRepository {
    <<interface>>
    +guardar(mascota) bool
    +listar_por_usuario(id) list
  }
  class AplicacionRepository {
    <<interface>>
    +guardar(aplicacion) bool
    +listar_por_mascota(id) list
  }
  class ProductoRepository {
    <<interface>>
    +listar_por_especie(id) list
  }
  class PoolConexiones {
    +obtener() Connection
  }

  Mascota "1" *-- "*" Aplicacion : historial
  Aplicacion "*" --> "1" Producto : usa
  Mascota ..> Estado : calcula
  RadarProteccion o-- Mascota : ordena
  ColaNotificaciones o-- Alerta : contiene
  ServicioMascota ..> RadarProteccion : usa
  ServicioMascota ..> CatalogoProductos : usa
  ServicioMascota ..> MascotaRepository : usa
  ServicioMascota ..> AplicacionRepository : usa
  ServicioAlertas ..> ColaNotificaciones : encola
  CatalogoProductos ..> ProductoRepository : carga
  MascotaRepository ..> PoolConexiones : obtiene
  AplicacionRepository ..> PoolConexiones : obtiene
  ProductoRepository ..> PoolConexiones : obtiene
```

## 5. Estructuras de datos y algoritmos

### 5.1 Estado de la pipeta (`Mascota.estado`)

Se calcula en cada consulta. No se guarda.

```
dias = fecha_vencimiento_de_ultima_aplicacion - hoy
si no hay aplicaciones:  ROJO
si dias <= 3:            ROJO      (incluye vencidas)
si dias <= 10:           AMARILLO
si no:                   VERDE
```

Complejidad: O(1) por mascota.

### 5.2 Radar de protección (`RadarProteccion`, heap)

Objetivo: mostrar las N mascotas más urgentes.

```
heap = heapq.nsmallest(n, mascotas, key=lambda m: m.dias_restantes())
```

- Estructura: lista usada como min-heap (`heapq`).
- Complejidad: O(m log n), con m mascotas y n resultados. Para n pequeño es mejor que ordenar todo (O(m log m)).
- Uso: la pantalla Radar y la lista de alertas.

### 5.3 Cola de notificaciones (`ColaNotificaciones`, FIFO)

```
encolar(alerta):          cola.append(alerta)            O(1)
desencolar():             return cola.popleft()          O(1)

worker():
  mientras cola no vacía:
    alerta = desencolar()
    si enviar(alerta) falla y alerta.intentos < 3:
        alerta.intentos += 1
        encolar(alerta)
    si no: registrar resultado
```

- Estructura: `collections.deque`.
- Garantiza que los avisos salgan en el orden en que se generaron.
- Los reintentos vuelven al final de la cola: un fallo no bloquea a los demás.

### 5.4 Búsqueda de producto por peso (`CatalogoProductos`)

Estructura: un diccionario por especie con la lista de productos ordenada por `peso_min`.

```
buscar_por_peso(especie, peso):
  lista = indice[especie]                       # ordenada por peso_min
  i = bisect_right(lista.peso_min, peso) - 1    # último producto con peso_min <= peso
  candidatos = lista[max(0, i-k) : i+1]          # k pequeño para rangos solapados
  return [p for p in candidatos if p.admite_peso(peso)]
```

- Complejidad: O(log n) para encontrar el índice, más un recorrido corto.
- Si los rangos se solapan, se revisan `k` anteriores. Si el catálogo crece mucho con rangos solapados, se reemplaza por un árbol de intervalos.

### 5.5 Registrar una aplicación (`ServicioMascota.aplicar_pipeta`)

```
aplicar_pipeta(mascota, producto):
  si not producto.admite_peso(mascota.peso):  error 422
  fecha_vencimiento = hoy + producto.duracion_dias
  guardar Aplicacion(mascota.id, producto.id, hoy, producto.duracion_dias, fecha_vencimiento)
  return nuevo estado de la mascota
```

### 5.6 Alta de lead (`landing`)

```
registrar_lead(nombre, email, origen):
  si nombre vacío o email no válido: error 400
  intentar INSERT en leads
  si error 1062 (email duplicado): return "ya registrado"
  return "ok"
```

## 6. Diagramas de flujo

### 6.1 Confirmar una aplicación desde Flet

```mermaid
flowchart TD
  A[Flet: toca Confirmar] --> B[POST /api/aplicaciones]
  B --> C{Token válido?}
  C -- no --> D[401 Unauthorized]
  C -- sí --> E[ServicioMascota.aplicar_pipeta]
  E --> F{Producto admite el peso?}
  F -- no --> G[422 peso fuera de rango]
  F -- sí --> H[AplicacionRepository.guardar]
  H --> I[(MySQL pipetapp)]
  I --> J[200 + nuevo estado]
  J --> K[Flet actualiza el anillo]
```

### 6.2 Alertas diarias

```mermaid
flowchart TD
  T[Tarea diaria programada] --> L[Listar mascotas activas]
  L --> E[Calcular estado de cada mascota]
  E --> Q{Estado AMARILLO o ROJO?}
  Q -- no --> F[Fin]
  Q -- sí --> C[ColaNotificaciones.encolar]
  C --> W[Worker: desencolar]
  W --> N[Enviar notificación]
  N --> OK{Enviada?}
  OK -- sí --> F
  OK -- no --> R{Intentos < 3?}
  R -- sí --> C
  R -- no --> X[Registrar fallo]
```

### 6.3 Formulario de la landing

```mermaid
flowchart TD
  V[Visitante completa formulario] --> VAL{Nombre y email válidos?}
  VAL -- no --> ERR[Mostrar error]
  VAL -- sí --> INS[INSERT en leads - pipetapp_landing]
  INS --> DUP{Email duplicado?}
  DUP -- sí --> M1[Mensaje: ya estás registrado]
  DUP -- no --> M2[Mensaje: gracias]
```

## 7. Endpoints de la API (FastAPI)

| Método | Ruta | Uso |
|---|---|---|
| POST | `/api/auth/login` | Inicio de sesión, devuelve token |
| GET | `/api/mascotas` | Listar mascotas del usuario |
| POST | `/api/mascotas` | Alta de mascota |
| GET | `/api/mascotas/{id}` | Detalle de mascota |
| PUT | `/api/mascotas/{id}/peso` | Actualizar peso |
| POST | `/api/aplicaciones` | Registrar pipeta aplicada |
| GET | `/api/radar?n=5` | Top N mascotas más urgentes (heap) |
| GET | `/api/productos?especie=&peso=` | Productos que sirven para ese peso (bisect) |

Pendiente de definir: mecanismo del token (JWT o token opaco).

## 8. Escala a 10.000 usuarios

- Pool de conexiones en `core/infra/`.
- Índices de la sección 3.1.
- Notificaciones fuera del request, mediante la cola de la sección 5.3.
- Caché del radar climático por ciudad, con TTL de varias horas.
- Sesiones sin estado en el servidor.

## 9. Fuera de alcance (v1)

- Plan Piloto Automático: compra y logística de productos. Queda como idea para más adelante.
- Árboles y pilas: no se implementan hasta que el catálogo o las funciones lo justifiquen.
- Hogares y familiares (plan Manada): se agregan en una versión posterior.
