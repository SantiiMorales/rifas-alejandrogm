# Backend — Rifas Alejandro GM API

API REST para la gestión de rifas, boletos, abonos multimoneda, tasas de cambio y finanzas del operador. Construida con FastAPI, SQLAlchemy y SQLite.

## Stack

- Python 3.11+
- FastAPI + Uvicorn
- SQLAlchemy 2.x
- Pydantic v2
- PyJWT + bcrypt
- SQLite persistente (`rifas.db` por defecto)
- pytest + httpx para pruebas

## Estructura

```
backend/
├── app/
│   ├── main.py          # App FastAPI, CORS, middleware de /docs y rutas base
│   ├── config.py        # Carga de .env y flags de configuración
│   ├── database.py      # Engine, SessionLocal y Base de SQLAlchemy
│   ├── models.py        # Modelos ORM (Raffle, Ticket, Payment, ExchangeRate)
│   ├── schemas.py       # Schemas Pydantic de entrada/salida
│   ├── auth.py          # Login, JWT y dependencia get_current_admin
│   ├── seed.py          # Datos semilla iniciales
│   └── routers/
│       ├── auth.py
│       ├── raffles.py
│       ├── tickets.py
│       ├── finances.py
│       └── public.py
├── tests/
│   ├── verify_api.py    # Suite principal de verificación
│   ├── test_api.py
│   └── quick_test.py
├── .env.example
├── Dockerfile
├── requirements.txt
└── run.py               # Arranque local en el puerto 8000
```

## Instalación local

```powershell
python -m pip install -r backend/requirements.txt
python backend/run.py
```

La API queda en `http://localhost:8000`.

## Variables de entorno

El archivo `backend/.env` se carga automáticamente al importar `app.config`. En Docker las variables llegan por `environment` desde `docker-compose.yml` y el `.env` del proyecto.

| Variable | Por defecto | Descripción |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./rifas.db` | Cadena de conexión SQLAlchemy |
| `ADMIN_USERNAME` | `admin` | Usuario del panel administrativo |
| `ADMIN_PASSWORD` | `admin123` | Contraseña del panel administrativo |
| `JWT_SECRET_KEY` | valor de desarrollo | Clave para firmar tokens JWT |
| `JWT_EXPIRE_HOURS` | `168` | Vigencia del token en horas |
| `DOCS_USERNAME` | vacío | Usuario de Basic Auth para la documentación |
| `DOCS_PASSWORD` | vacío | Contraseña de Basic Auth para la documentación |
| `ENV_FILE` | vacío | Ruta explícita a un archivo `.env` (opcional) |

Orden de búsqueda del `.env`: `ENV_FILE`, `backend/.env`, raíz del proyecto, directorio de trabajo actual. No se sobrescriben variables ya definidas en el entorno.

## Protección de la documentación

Las rutas `/docs`, `/docs/oauth2-redirect`, `/redoc` y `/openapi.json` se protegen con **Basic Auth a nivel de middleware**, independiente del login JWT de la aplicación.

- Si `DOCS_USERNAME` y `DOCS_PASSWORD` están definidas, se exige el header `Authorization: Basic ...`.
- Si faltan o no coinciden, responde `401` con `WWW-Authenticate: Basic realm="documentation"` y el navegador muestra el prompt.
- Si ambas variables están vacías, la documentación queda abierta (útil en desarrollo).
- La comparación se hace con `secrets.compare_digest`.
- El resto de la API (`/`, `/api/health`, `/api/*`) no se ve afectado.

## Endpoints

### Base

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/` | No | Información básica de la API |
| GET | `/api/health` | No | Health check |
| GET | `/docs`, `/redoc`, `/openapi.json` | Basic opcional | Documentación |

### Autenticación

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/auth/login` | No | Login y emisión de JWT |
| GET | `/api/auth/me` | Bearer | Valida el token actual |

### Rifas

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/raffles/active` | No | Rifa activa o la más reciente |
| GET | `/api/raffles` | No | Lista de rifas |
| GET | `/api/raffles/{raffle_id}` | No | Detalle de una rifa |
| POST | `/api/raffles` | Bearer | Crea una rifa y reemplaza las anteriores de forma atómica |
| PUT | `/api/raffles/{raffle_id}/activate` | Bearer | Activa una rifa |

### Boletos

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/raffles/{raffle_id}/tickets` | No | Lista boletos con filtros `status`, `search`, `reserved_filter`, `special_draw_only`, `game_filter` |
| GET | `/api/tickets/{ticket_id}` | No | Detalle de un boleto |
| POST | `/api/tickets/{ticket_id}/reserve` | Bearer | Aparta un boleto con abono inicial opcional |
| POST | `/api/tickets/{ticket_id}/payment` | Bearer | Registra un abono |
| POST | `/api/tickets/{ticket_id}/release` | Bearer | Libera el boleto y elimina sus pagos |

### Finanzas

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/finances/summary` | No | Resumen multidivisa, inversión y punto de equilibrio |
| GET | `/api/finances/chart?period=day\|week` | No | Serie de recaudación por período |
| GET | `/api/finances/daily-sales?date=YYYY-MM-DD` | No | Ventas de un día |
| GET | `/api/finances/rates` | No | Tasas de cambio actuales |
| PUT | `/api/finances/rates` | Bearer | Actualiza tasas de cambio |

### Público

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/public/ticket?query=&raffle_id=` | No | Consulta pública por número de boleto o celular |

## Pruebas

Desde la raíz del repositorio:

```powershell
python backend/tests/verify_api.py
```

La suite usa `httpx.ASGITransport` contra la app y valida health, autenticación, creación de rifas, boletos y finanzas.

## Docker (desarrollo)

```powershell
docker compose up -d --build
```

El contenedor expone el puerto `8000` y persiste SQLite en el volumen `rifas_data` montado en `/app/data`. Las variables de configuración se inyectan desde `docker-compose.yml` usando el `.env` del proyecto.

## Despliegue en el VPS

El repositorio de producción vive en `/srv/apps/rifas` y se despliega con `docker-compose.prod.yml`. Ese archivo define el servicio `rifas-api` (nombre de contenedor estable), la red externa `proxy`, el bind mount `/srv/data/rifas:/app/data` y las variables desde `/srv/apps/rifas/.env`.

```bash
cd /srv/apps/rifas
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml logs -f rifas-api
```

Caddy debe apuntar a `rifas-api:8000` dentro de la red `proxy`. No usar `docker-compose.yml` en producción: ese archivo es solo para desarrollo local.
