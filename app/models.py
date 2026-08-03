from datetime import date, datetime, timezone
from typing import Optional, List
import uuid
import secrets
from pydantic import EmailStr
from sqlmodel import Field, SQLModel, Relationship
from enum import Enum

import hashlib

def utcnow():
    return datetime.now(timezone.utc)

def generate_qr_token():
    return secrets.token_urlsafe(32)

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def encrypt_token(token: str) -> str:
    from app.core.security import fernet
    return fernet.encrypt(token.encode()).decode()

def decrypt_token(encrypted_token: str) -> str:
    from app.core.security import fernet
    return fernet.decrypt(encrypted_token.encode()).decode()

# --- Enums ---
class EstadoMembresia(str, Enum):
    ACTIVA = "activa"
    VENCIDA = "vencida"
    CANCELADA = "cancelada"
    AGOTADA = "agotada"

# --- Usuario (Socio) ---
class UsuarioBase(SQLModel):
    nombre: str = Field(min_length=2)
    email: Optional[EmailStr] = Field(default=None, unique=True)
    telefono: str = Field(regex=r"^\+?[0-9]{7,15}$")
    rol: str = Field(default="USER")

class Usuario(UsuarioBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    fecha_registro: date = Field(default_factory=date.today)
    qr_token: str = Field(default_factory=lambda: encrypt_token(generate_qr_token()), unique=True, index=True)
    hashed_password: Optional[str] = Field(default=None)
    
    membresias: List["Membresia"] = Relationship(back_populates="usuario", sa_relationship_kwargs={"lazy": "select"})

    def get_decrypted_qr_token(self) -> str:
        return decrypt_token(self.qr_token)

class UsuarioCreate(UsuarioBase):
    pass

class UsuarioRead(UsuarioBase):
    id: uuid.UUID
    fecha_registro: date
    qr_token: str

class UsuarioUpdate(SQLModel):
    nombre: Optional[str] = Field(default=None, min_length=2)
    email: Optional[EmailStr] = None
    telefono: Optional[str] = Field(default=None, regex=r"^\+?[0-9]{7,15}$")

# --- Plan ---
class PlanBase(SQLModel):
    nombre: str
    precio: float = Field(gt=0)
    duracion_dias: int = Field(gt=0)
    limite_clases: Optional[int] = Field(default=None, ge=1)

class Plan(PlanBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    
    membresias: List["Membresia"] = Relationship(back_populates="plan", sa_relationship_kwargs={"lazy": "select"})

class PlanCreate(PlanBase):
    pass

class PlanRead(PlanBase):
    id: int

# --- Membresia ---
class MembresiaBase(SQLModel):
    usuario_id: uuid.UUID = Field(foreign_key="usuario.id", index=True)
    plan_id: int = Field(foreign_key="plan.id", index=True)
    fecha_inicio: date

class Membresia(MembresiaBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    fecha_fin: date
    estado: str = Field(default=EstadoMembresia.ACTIVA.value) # activa, vencida, cancelada, agotada
    clases_restantes: Optional[int] = None
    
    usuario: "Usuario" = Relationship(back_populates="membresias", sa_relationship_kwargs={"lazy": "select"})
    plan: "Plan" = Relationship(back_populates="membresias", sa_relationship_kwargs={"lazy": "select"})
    pagos: List["Pago"] = Relationship(back_populates="membresia", sa_relationship_kwargs={"lazy": "select"})

class MembresiaCreate(MembresiaBase):
    pass

class MembresiaRead(MembresiaBase):
    id: uuid.UUID
    fecha_fin: date
    estado: str
    clases_restantes: Optional[int] = None

# --- Pago ---
class PagoBase(SQLModel):
    membresia_id: uuid.UUID = Field(foreign_key="membresia.id")
    monto: float
    metodo_pago: str # efectivo, transferencia, otro

class Pago(PagoBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    fecha_pago: datetime = Field(default_factory=utcnow)
    
    membresia: "Membresia" = Relationship(back_populates="pagos", sa_relationship_kwargs={"lazy": "select"})

class PagoCreate(PagoBase):
    pass

class PagoRead(PagoBase):
    id: uuid.UUID
    fecha_pago: datetime

# --- Asistencia (Check-In) ---
class AsistenciaBase(SQLModel):
    usuario_id: uuid.UUID = Field(foreign_key="usuario.id")
    membresia_id: uuid.UUID = Field(foreign_key="membresia.id")

class Asistencia(AsistenciaBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    fecha_hora: datetime = Field(default_factory=utcnow, index=True)

class AsistenciaRead(AsistenciaBase):
    id: int
    fecha_hora: datetime
