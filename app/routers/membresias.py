import uuid
import logging
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_session
from app.models import Membresia, MembresiaCreate, MembresiaRead, Plan, Usuario, EstadoMembresia
from app.models import Pago, PagoCreate, PagoRead

logger = logging.getLogger("fitmanage.membresias")
router = APIRouter(prefix="/membresias", tags=["Membresias y Pagos"])

from typing import List
from sqlmodel import select

@router.get("/", response_model=List[MembresiaRead])
def get_membresias(session: Session = Depends(get_session)):
    membresias = session.exec(select(Membresia)).all()
    return membresias


@router.post("/", response_model=MembresiaRead, status_code=status.HTTP_201_CREATED)
def create_membresia(membresia: MembresiaCreate, session: Session = Depends(get_session)):
    try:
        usuario = session.get(Usuario, membresia.usuario_id)
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
            
        plan = session.get(Plan, membresia.plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan no encontrado")
            
        from datetime import date
        if membresia.fecha_inicio > date.today():
            raise HTTPException(status_code=400, detail="La fecha de inicio no puede ser en el futuro")
            
        fecha_fin = membresia.fecha_inicio + timedelta(days=plan.duracion_dias)
        
        if fecha_fin <= membresia.fecha_inicio:
            raise HTTPException(status_code=400, detail="La fecha de fin debe ser posterior a la fecha de inicio")
            
        db_membresia = Membresia.model_validate(membresia, update={"fecha_fin": fecha_fin, "estado": EstadoMembresia.ACTIVA.value, "clases_restantes": plan.limite_clases})
        session.add(db_membresia)
        session.commit()
        session.refresh(db_membresia)
        return db_membresia
    except HTTPException:
        raise
    except IntegrityError as e:
        session.rollback()
        logger.error(f"Error de integridad al crear membresía: {e}")
        raise HTTPException(status_code=400, detail="Error de integridad en base de datos.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado al crear membresía: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.put("/{id}/estado", response_model=MembresiaRead)
def update_estado_membresia(id: uuid.UUID, nuevo_estado: str, session: Session = Depends(get_session)):
    try:
        membresia = session.get(Membresia, id)
        if not membresia:
            raise HTTPException(status_code=404, detail="Membresía no encontrada")
            
        # Máquina de estados básica
        estado_actual = membresia.estado
        
        valid_transitions = {
            EstadoMembresia.ACTIVA.value: [EstadoMembresia.VENCIDA.value, EstadoMembresia.CANCELADA.value, EstadoMembresia.AGOTADA.value],
            EstadoMembresia.VENCIDA.value: [EstadoMembresia.CANCELADA.value],
            EstadoMembresia.AGOTADA.value: [EstadoMembresia.CANCELADA.value],
            EstadoMembresia.CANCELADA.value: []
        }
        
        if estado_actual != nuevo_estado:
            if nuevo_estado not in valid_transitions.get(estado_actual, []):
                raise HTTPException(
                    status_code=400, 
                    detail=f"Transición inválida de estado: no se puede pasar de '{estado_actual}' a '{nuevo_estado}'"
                )
            
        membresia.estado = nuevo_estado
        session.add(membresia)
        session.commit()
        session.refresh(membresia)
        return membresia
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Error al actualizar estado de membresía: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.post("/{id}/pagos", response_model=PagoRead, status_code=status.HTTP_201_CREATED)
def create_pago(id: uuid.UUID, pago: PagoCreate, session: Session = Depends(get_session)):
    try:
        membresia = session.get(Membresia, id)
        if not membresia:
            raise HTTPException(status_code=404, detail="Membresía no encontrada")
            
        if pago.membresia_id != id:
            raise HTTPException(status_code=400, detail="El ID de la membresía en el path no coincide con el payload")
            
        db_pago = Pago.model_validate(pago)
        session.add(db_pago)
        session.commit()
        session.refresh(db_pago)
        return db_pago
    except HTTPException:
        raise
    except IntegrityError as e:
        session.rollback()
        logger.error(f"Error de integridad al registrar pago: {e}")
        raise HTTPException(status_code=400, detail="Error de integridad.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado al registrar pago: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")
