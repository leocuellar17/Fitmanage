import logging
from datetime import date, datetime
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlmodel import Session, select, update
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel

from app.database import get_session
from app.models import Usuario, Membresia, Plan, Asistencia, EstadoMembresia

logger = logging.getLogger("fitmanage.checkin")
router = APIRouter(prefix="/check-in", tags=["Check-In"])

class CheckInRequest(BaseModel):
    qr_token: str

def format_response(status_val, message, usuario=None, plan=None, clases_restantes=None, fecha_fin=None, status_code=200):
    content = {
        "status": status_val,
        "message": message,
        "socio": {
            "nombre": usuario.nombre if usuario else None,
            "id": str(usuario.id) if usuario else None
        },
        "membresia": {
            "tipo": plan.nombre if plan else None,
            "clases_restantes": clases_restantes,
            "fecha_fin": str(fecha_fin) if fecha_fin else None
        }
    }
    return JSONResponse(status_code=status_code, content=content)

@router.post("/")
def procesar_checkin(request: CheckInRequest, session: Session = Depends(get_session)):
    try:
        usuarios = session.exec(select(Usuario)).all()
        usuario = None
        for u in usuarios:
            try:
                if u.get_decrypted_qr_token() == request.qr_token:
                    usuario = u
                    break
            except Exception as e:
                import logging
                logging.error(f"Error descifrando token para usuario {u.id}: {e}")
                continue
                
        if not usuario:
            return format_response("denied", "Token QR no encontrado o inválido", status_code=status.HTTP_404_NOT_FOUND)

        # Validar 1 check-in por usuario por día
        hoy = date.today()
        inicio_dia = datetime.combine(hoy, datetime.min.time())
        fin_dia = datetime.combine(hoy, datetime.max.time())
        
        checkin_previo = session.exec(
            select(Asistencia)
            .where(Asistencia.usuario_id == usuario.id)
            .where(Asistencia.fecha_hora >= inicio_dia)
            .where(Asistencia.fecha_hora <= fin_dia)
        ).first()
        
        if checkin_previo:
            return format_response("denied", "Ya realizaste un check-in el día de hoy", usuario, status_code=status.HTTP_403_FORBIDDEN)

        membresia = session.exec(
            select(Membresia)
            .where(Membresia.usuario_id == usuario.id)
            .where(Membresia.estado == EstadoMembresia.ACTIVA.value)
            .order_by(Membresia.fecha_fin.desc())
        ).first()

        if not membresia:
            return format_response("denied", "El socio no posee una membresía activa", usuario, status_code=status.HTTP_403_FORBIDDEN)

        plan = session.get(Plan, membresia.plan_id)

        if hoy > membresia.fecha_fin:
            membresia.estado = EstadoMembresia.VENCIDA.value
            session.add(membresia)
            session.commit()
            return format_response("denied", f"Membresía vencida el {membresia.fecha_fin}", usuario, plan, membresia.clases_restantes, membresia.fecha_fin, status_code=status.HTTP_403_FORBIDDEN)

        if plan and plan.limite_clases is not None:
            if membresia.clases_restantes is None or membresia.clases_restantes <= 0:
                membresia.estado = EstadoMembresia.AGOTADA.value
                session.add(membresia)
                session.commit()
                return format_response("denied", "Sin clases disponibles en la tiquetera", usuario, plan, 0, membresia.fecha_fin, status_code=status.HTTP_403_FORBIDDEN)
            
            session.exec(
                update(Membresia)
                .where(Membresia.id == membresia.id)
                .where(Membresia.clases_restantes > 0)
                .values(clases_restantes=Membresia.clases_restantes - 1)
            )
            session.commit()
            session.refresh(membresia)
            
            if membresia.clases_restantes == 0:
                membresia.estado = EstadoMembresia.AGOTADA.value
                session.add(membresia)
                session.commit()

        nueva_asistencia = Asistencia(
            usuario_id=usuario.id,
            membresia_id=membresia.id
        )
        session.add(nueva_asistencia)
        session.commit()

        return format_response("success", "¡ACCESO AUTORIZADO!", usuario, plan, membresia.clases_restantes, membresia.fecha_fin, status_code=status.HTTP_200_OK)

    except IntegrityError as e:
        session.rollback()
        logger.error(f"Error de integridad en checkin: {e}")
        return format_response("error", "Error de base de datos durante el check-in", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado en checkin: {e}")
        return format_response("error", "Ocurrió un error inesperado", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
