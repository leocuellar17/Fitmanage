import asyncio
import logging
from datetime import date, timedelta
from fastapi import APIRouter

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pytz import timezone
from sqlmodel import Session, select

from app.database import engine
from app.models import Membresia, Usuario, EstadoMembresia

logger = logging.getLogger("fitmanage.jobs")

router = APIRouter(
    prefix="/admin/jobs",
    tags=["Admin - Background Jobs"],
)

# ──────────────────────────────────────────────
# Instancia única del scheduler
# ──────────────────────────────────────────────
bogota_tz = timezone("America/Bogota")
scheduler = AsyncIOScheduler(timezone=bogota_tz)


# ──────────────────────────────────────────────
# TAREA 1 — Barrido de membresías vencidas
# ──────────────────────────────────────────────
def job_actualizar_membresias_vencidas() -> int:
    """
    Consulta todas las membresías activas y marca como VENCIDA aquellas
    cuya fecha_fin haya expirado o cuyas clases_restantes llegaron a 0.
    """
    actualizadas = 0
    try:
        with Session(engine) as session:
            hoy = date.today()

            statement = select(Membresia).where(
                Membresia.estado == EstadoMembresia.ACTIVA.value
            )
            membresias_activas = session.exec(statement).all()

            for membresia in membresias_activas:
                debe_vencer = False
                nuevo_estado = EstadoMembresia.VENCIDA.value

                if membresia.fecha_fin < hoy:
                    debe_vencer = True

                if (
                    membresia.clases_restantes is not None
                    and membresia.clases_restantes <= 0
                ):
                    debe_vencer = True
                    nuevo_estado = EstadoMembresia.AGOTADA.value

                if debe_vencer:
                    membresia.estado = nuevo_estado
                    session.add(membresia)
                    actualizadas += 1

            if actualizadas > 0:
                session.commit()

            logger.info("[CRON] Barrido completado: %d actualizadas.", actualizadas)
    except Exception as exc:
        logger.error("[CRON] Error en job_actualizar_membresias_vencidas: %s", exc, exc_info=True)
    return actualizadas


# ──────────────────────────────────────────────
# TAREA 2 — Detección preventiva de vencimientos
# ──────────────────────────────────────────────
def job_detectar_proximos_vencimientos() -> list[dict]:
    """
    Localiza membresías activas que vencerán en 3 días.
    """
    alertas: list[dict] = []
    try:
        with Session(engine) as session:
            fecha_objetivo = date.today() + timedelta(days=3)

            statement = (
                select(Membresia, Usuario)
                .join(Usuario, Membresia.usuario_id == Usuario.id)
                .where(Membresia.estado == EstadoMembresia.ACTIVA.value)
                .where(Membresia.fecha_fin == fecha_objetivo)
            )
            resultados = session.exec(statement).all()

            for membresia, usuario in resultados:
                alerta = {
                    "usuario_id": str(usuario.id),
                    "nombre": usuario.nombre,
                    "email": usuario.email,
                    "telefono": usuario.telefono,
                    "membresia_id": str(membresia.id),
                    "fecha_fin": str(membresia.fecha_fin),
                    "clases_restantes": membresia.clases_restantes,
                }
                alertas.append(alerta)
                logger.info(
                    "[ALERTA] Membresía próxima a vencer → Socio: %s, vence: %s",
                    usuario.nombre, membresia.fecha_fin
                )
    except Exception as exc:
        logger.error("[CRON] Error en job_detectar_proximos_vencimientos: %s", exc, exc_info=True)
    return alertas


# ──────────────────────────────────────────────
# Wrappers Asíncronos
# ──────────────────────────────────────────────
async def async_job_actualizar_membresias_vencidas() -> int:
    return await asyncio.to_thread(job_actualizar_membresias_vencidas)


async def async_job_detectar_proximos_vencimientos() -> list[dict]:
    from app.core.mail import enviar_correo_async
    
    alertas = await asyncio.to_thread(job_detectar_proximos_vencimientos)
    
    for alerta in alertas:
        if alerta.get("email"):
            template_body = {
                "nombre": alerta.get("nombre"),
                "fecha_fin": alerta.get("fecha_fin"),
                "clases_restantes": alerta.get("clases_restantes")
            }
            asyncio.create_task(
                enviar_correo_async(
                    email_to=alerta["email"],
                    subject="¡Tu membresía está por vencer!",
                    template_name="alerta_vencimiento.html",
                    template_body=template_body
                )
            )
    return alertas


# ──────────────────────────────────────────────
# Registro de tareas
# ──────────────────────────────────────────────
def configurar_tareas() -> None:
    scheduler.add_job(
        async_job_actualizar_membresias_vencidas,
        trigger=CronTrigger(hour=0, minute=0, timezone=bogota_tz),
        id="barrido_membresias_vencidas",
        name="Barrido diario de membresías vencidas",
        replace_existing=True,
    )
    scheduler.add_job(
        async_job_detectar_proximos_vencimientos,
        trigger=CronTrigger(hour=8, minute=0, timezone=bogota_tz),
        id="deteccion_proximos_vencimientos",
        name="Detección de vencimientos próximos",
        replace_existing=True,
    )
    logger.info("[SCHEDULER] Tareas CRON registradas correctamente.")


# ──────────────────────────────────────────────
# Endpoints Administrativos
# ──────────────────────────────────────────────
@router.post("/ejecutar-vencimientos")
def trigger_barrido_vencimientos():
    logger.info("Ejecutando manualmente barrido de membresías vencidas.")
    actualizadas = job_actualizar_membresias_vencidas()
    return {"status": "ejecutado", "mensaje": f"Barrido completado: {actualizadas} actualizadas."}


@router.post("/ejecutar-alertas-vencimiento")
def trigger_alertas_vencimiento():
    logger.info("Ejecutando manualmente alertas de membresías por vencer.")
    alertas = job_detectar_proximos_vencimientos()
    return {"status": "ejecutado", "total_alertas": len(alertas), "socios_proximos_a_vencer": alertas}


@router.get("/estado")
def obtener_estado_scheduler():
    logger.info("Consultando el estado del scheduler.")
    jobs = scheduler.get_jobs()
    tareas = [{"id": job.id, "nombre": job.name, "proxima_ejecucion": str(job.next_run_time)} for job in jobs]
    return {"scheduler_activo": scheduler.running, "total_tareas": len(tareas), "tareas": tareas}
