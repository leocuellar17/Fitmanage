from fastapi import APIRouter, Depends
from typing import List, Dict
from sqlmodel import Session, select
from sqlalchemy import func
from app.database import get_session
from app.models import Asistencia, Usuario
from app.core.auth import get_current_user

router = APIRouter(prefix="/asistencias", tags=["Asistencias"])

@router.get("/horas-pico", response_model=List[Dict[str, int]])
def get_horas_pico(
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Retorna la cantidad de asistencias agrupadas por hora del día.
    """
    # Extraer la hora de la columna fecha_hora
    hour_expr = func.extract('hour', Asistencia.fecha_hora).label("hora")
    
    query = (
        select(hour_expr, func.count(Asistencia.id))
        .group_by(hour_expr)
        .order_by(hour_expr)
    )
    
    results = session.exec(query).all()
    
    # Formatear la salida a [{"hora": 6, "total": 15}, ...]
    data = [{"hora": int(hora), "total": total} for hora, total in results]
    
    return data
