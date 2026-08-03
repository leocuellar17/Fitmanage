import logging
from sqlmodel import Session, select
from datetime import date
from sqlalchemy.exc import SQLAlchemyError
from .models import Membresia, EstadoMembresia

logger = logging.getLogger("fitmanage.crud")

def actualizar_estados_membresias(session: Session) -> int:
    """
    Verifica la base de datos, compara la fecha_fin de las membresías con la fecha actual,
    y cambia el estado a 'vencida' / 'agotada' de forma automática para aquellas que ya
    hayan caducado o consumido todas sus clases.
    """
    try:
        statement = select(Membresia).where(
            Membresia.estado == EstadoMembresia.ACTIVA.value
        )
        membresias_activas = session.exec(statement).all()
        hoy = date.today()

        actualizadas = 0
        for membresia in membresias_activas:
            if membresia.fecha_fin < hoy:
                membresia.estado = EstadoMembresia.VENCIDA.value
                session.add(membresia)
                actualizadas += 1
            elif membresia.clases_restantes is not None and membresia.clases_restantes <= 0:
                membresia.estado = EstadoMembresia.AGOTADA.value
                session.add(membresia)
                actualizadas += 1

        if actualizadas > 0:
            session.commit()

        return actualizadas
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Error de BD al actualizar estados de membresias: {e}")
        return 0
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado al actualizar estados de membresias: {e}")
        return 0
