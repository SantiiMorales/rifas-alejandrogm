import base64
import binascii
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import (
    get_redoc_html,
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.responses import JSONResponse, PlainTextResponse

from .config import DOCS_PASSWORD, DOCS_USERNAME, docs_protection_enabled
from .database import Base, SessionLocal, engine
from .seed import seed_initial_data
from .routers import auth, finances, public, raffles, tickets

DOCS_PATHS = {"/docs", "/docs/oauth2-redirect", "/redoc", "/openapi.json"}


def _has_valid_docs_credentials(request: Request) -> bool:
    authorization = request.headers.get("authorization", "")
    scheme, _, encoded = authorization.partition(" ")
    if scheme.lower() != "basic" or not encoded:
        return False

    try:
        decoded = base64.b64decode(encoded, validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return False

    username, separator, password = decoded.partition(":")
    if not separator:
        return False

    username_ok = secrets.compare_digest(username.encode(), DOCS_USERNAME.encode())
    password_ok = secrets.compare_digest(password.encode(), DOCS_PASSWORD.encode())
    return username_ok and password_ok


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicialización de tablas y datos semilla
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Migración segura en SQLite si la BD ya existía sin las nuevas columnas
        from sqlalchemy import text
        try:
            res = db.execute(text("PRAGMA table_info(raffles)")).fetchall()
            cols = [r[1] for r in res]
            if "scheme" not in cols:
                db.execute(text("ALTER TABLE raffles ADD COLUMN scheme VARCHAR(50) DEFAULT 'standard_100'"))
                db.commit()
        except Exception as e:
            print("[Migration] Notice on raffles:", e)

        try:
            res = db.execute(text("PRAGMA table_info(tickets)")).fetchall()
            cols = [r[1] for r in res]
            if "numbers_json" not in cols:
                db.execute(text("ALTER TABLE tickets ADD COLUMN numbers_json TEXT"))
                db.commit()
        except Exception as e:
            print("[Migration] Notice on tickets:", e)

        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Rifas Alejandro GM - API",
    description="Sistema de gestión y venta de boletos con soporte multimoneda (USD, COP, BS)",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# CORS para comunicación con el frontend Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusión de routers
app.include_router(auth.router)
app.include_router(raffles.router)
app.include_router(tickets.router)
app.include_router(finances.router)
app.include_router(public.router)


@app.middleware("http")
async def protect_documentation(request: Request, call_next):
    path = request.url.path.rstrip("/") or "/"
    if path not in DOCS_PATHS or not docs_protection_enabled():
        return await call_next(request)

    if _has_valid_docs_credentials(request):
        return await call_next(request)

    return PlainTextResponse(
        "Autenticación requerida para la documentación.",
        status_code=401,
        headers={"WWW-Authenticate": 'Basic realm="documentation"'},
    )


@app.get("/docs", include_in_schema=False)
def swagger_docs():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=f"{app.title} - Documentación",
        oauth2_redirect_url="/docs/oauth2-redirect",
    )


@app.get("/docs/oauth2-redirect", include_in_schema=False)
def swagger_oauth2_redirect():
    return get_swagger_ui_oauth2_redirect_html()


@app.get("/redoc", include_in_schema=False)
def redoc_docs():
    return get_redoc_html(
        openapi_url="/openapi.json",
        title=f"{app.title} - ReDoc",
    )


@app.get("/openapi.json", include_in_schema=False)
def openapi_schema():
    return JSONResponse(app.openapi())


@app.get("/")
def root():
    return {
        "app": "Rifas Alejandro GM API",
        "status": "online",
        "mode": "sqlite-persistent",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}
