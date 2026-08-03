import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from app.database import get_session
from app.models import Plan, PlanCreate, PlanRead

logger = logging.getLogger("fitmanage.planes")
router = APIRouter(prefix="/planes", tags=["Planes"])

@router.post("/", response_model=PlanRead, status_code=status.HTTP_201_CREATED)
def create_plan(plan: PlanCreate, session: Session = Depends(get_session)):
    try:
        db_plan = Plan.model_validate(plan)
        session.add(db_plan)
        session.commit()
        session.refresh(db_plan)
        return db_plan
    except IntegrityError as e:
        session.rollback()
        logger.error(f"Error de integridad al crear plan: {e}")
        raise HTTPException(status_code=400, detail="Error de integridad en base de datos.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado al crear plan: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.get("/", response_model=List[PlanRead])
def read_planes(session: Session = Depends(get_session)):
    try:
        planes = session.exec(select(Plan)).all()
        return planes
    except Exception as e:
        logger.error(f"Error al leer planes: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")
