import uuid
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from app.database import get_session
from app.models import Usuario, UsuarioCreate, UsuarioRead, UsuarioUpdate

logger = logging.getLogger("fitmanage.usuarios")
router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

@router.post("/", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def create_usuario(usuario: UsuarioCreate, session: Session = Depends(get_session)):
    try:
        if usuario.email:
            existing = session.exec(select(Usuario).where(Usuario.email == usuario.email)).first()
            if existing:
                raise HTTPException(status_code=400, detail="El email ya está en uso")
        
        existing_phone = session.exec(select(Usuario).where(Usuario.telefono == usuario.telefono)).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail="El teléfono ya está en uso")

        import secrets
        from app.models import encrypt_token
        
        raw_qr_token = secrets.token_urlsafe(32)
        
        db_usuario = Usuario.model_validate(usuario)
        db_usuario.qr_token = encrypt_token(raw_qr_token)
        
        session.add(db_usuario)
        session.commit()
        session.refresh(db_usuario)
        
        # Devolver el token en texto plano solo por esta vez
        db_usuario.qr_token = raw_qr_token
        return db_usuario
    except HTTPException:
        raise
    except IntegrityError as e:
        session.rollback()
        logger.error(f"Error de integridad al crear usuario: {e}")
        raise HTTPException(status_code=400, detail="Error de integridad. Posible duplicidad de datos.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado al crear usuario: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.get("/", response_model=List[UsuarioRead])
def read_usuarios(session: Session = Depends(get_session)):
    try:
        usuarios = session.exec(select(Usuario)).all()
        return usuarios
    except Exception as e:
        logger.error(f"Error al leer usuarios: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.get("/{id}", response_model=UsuarioRead)
def read_usuario(id: uuid.UUID, session: Session = Depends(get_session)):
    try:
        usuario = session.get(Usuario, id)
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return usuario
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al leer usuario {id}: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.put("/{id}", response_model=UsuarioRead)
def update_usuario(id: uuid.UUID, usuario_update: UsuarioUpdate, session: Session = Depends(get_session)):
    try:
        db_usuario = session.get(Usuario, id)
        if not db_usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        
        if usuario_update.email and usuario_update.email != db_usuario.email:
            existing = session.exec(select(Usuario).where(Usuario.email == usuario_update.email)).first()
            if existing:
                raise HTTPException(status_code=400, detail="El email ya está en uso")
        
        if usuario_update.telefono and usuario_update.telefono != db_usuario.telefono:
            existing_phone = session.exec(select(Usuario).where(Usuario.telefono == usuario_update.telefono)).first()
            if existing_phone:
                raise HTTPException(status_code=400, detail="El teléfono ya está en uso")
        
        usuario_data = usuario_update.model_dump(exclude_unset=True)
        for key, value in usuario_data.items():
            setattr(db_usuario, key, value)
            
        session.add(db_usuario)
        session.commit()
        session.refresh(db_usuario)
        return db_usuario
    except HTTPException:
        raise
    except IntegrityError as e:
        session.rollback()
        logger.error(f"Error de integridad al actualizar usuario: {e}")
        raise HTTPException(status_code=400, detail="Error de integridad. Posible duplicidad de datos.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error inesperado al actualizar usuario {id}: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")
