import os
import logging
import aiofiles
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from app.database import create_db_and_tables, engine
from app.routers import usuarios, planes, membresias, checkin, jobs, notifications, analytics, reports, auth as router_auth
from app.routers.jobs import scheduler, configurar_tareas
from app.core import auth as core_auth
from app.models import Usuario
from sqlmodel import Session, select
from app.core.security import get_password_hash

# Configurar logging para ver los mensajes del scheduler en consola
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("fitmanage")


def seed_admin_user():
    admin_username = os.getenv("ADMIN_USERNAME", "admin")
    admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
    
    with Session(engine) as session:
        existing_admin = session.exec(
            select(Usuario).where((Usuario.nombre == admin_username) | (Usuario.email == admin_username))
        ).first()
        
        if not existing_admin:
            admin_user = Usuario(
                nombre=admin_username,
                email=f"{admin_username}@fitmanage.local", 
                telefono="+0000000000",
                rol="SUPERADMIN",
                hashed_password=get_password_hash(admin_password[:72])
            )
            session.add(admin_user)
            session.commit()
            logger.info(f"✅ Usuario super administrador '{admin_username}' sembrado exitosamente en PostgreSQL.")
        else:
            logger.info(f"✅ Usuario administrador '{admin_username}' ya existe.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Ciclo de vida de la aplicación:
    1. Crea las tablas de la BD si no existen.
    2. Siembra el usuario admin.
    3. Registra y levanta el scheduler.
    """
    # — Startup —
    create_db_and_tables()
    seed_admin_user()
    configurar_tareas()
    scheduler.start()
    logger.info("✅ APScheduler iniciado correctamente.")

    yield

    # — Shutdown —
    scheduler.shutdown(wait=False)
    logger.info("🛑 APScheduler detenido correctamente.")


app = FastAPI(
    title="FitManage Backend",
    description="Sistema de gestión integral para gimnasios — Backend API.",
    version="2.0.0",
    lifespan=lifespan,
)

# ── Middleware CORS ───────────────────────────
origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://localhost:5500",
    "http://127.0.0.1",
    "http://127.0.0.1:8000",
    "http://127.0.0.1:5500",
    "https://fitmanage-api.onrender.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────
app.include_router(router_auth.router)
app.include_router(usuarios.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(planes.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(membresias.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(checkin.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(jobs.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(notifications.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(analytics.router, dependencies=[Depends(core_auth.get_current_user)])
app.include_router(reports.router, dependencies=[Depends(core_auth.get_current_user)])

# ── Dashboard SPA ────────────────────────────
@app.get("/", response_class=HTMLResponse, tags=["Admin Dashboard"])
async def serve_dashboard():
    """
    Sirve la interfaz administrativa (SPA) desde el archivo index.html
    en la raíz de forma asíncrona.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    index_path = os.path.join(base_dir, "index.html")
    async with aiofiles.open(index_path, "r", encoding="utf-8") as f:
        return await f.read()

