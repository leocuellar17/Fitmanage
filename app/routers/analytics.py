from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Dict, List, Optional
from sqlmodel import Session, select, func
from sqlalchemy import cast, String

from app.database import get_session
from app.models import Asistencia, Usuario, Pago, Membresia
from app.core.auth import get_current_user
from sqlalchemy import case

router = APIRouter(
    prefix="/admin/analytics",
    tags=["Analytics"]
)

# 1. Esquema Pydantic para la respuesta de Asistencias
class PeakHoursResponse(BaseModel):
    # Diccionario donde la clave es la hora (ej: "06:00") y el valor es la cantidad de personas
    peak_hours: Dict[str, int]

@router.get("/peak-hours", response_model=PeakHoursResponse)
def get_peak_hours(
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene el volumen histórico de asistencias agrupadas por hora del día.
    Solo accesible para usuarios con rol ADMIN.
    """
    # 2. Validación de rol
    if current_user.rol != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para acceder a esta información"
        )
    
    # 3. Construcción de la consulta con funciones de agregación
    # func.extract('hour', ...) obtiene la hora (0-23) directamente en el motor SQL
    hour_expr = func.extract('hour', Asistencia.fecha_hora).label("hour")
    
    query = (
        select(hour_expr, func.count(Asistencia.id))
        .group_by(hour_expr)
        .order_by(hour_expr)
    )
    
    # Ejecutamos la consulta
    results = session.exec(query).all()
    
    # 4. Formatear el resultado como diccionario { "06:00": 15, "18:00": 45 }
    peak_hours_data = {}
    for hour_val, count in results:
        # PostgreSQL/SQLite pueden devolver float o int al usar extract. Lo convertimos a entero
        hour_int = int(hour_val)
        # Formateamos a cadena "HH:00"
        hour_str = f"{hour_int:02d}:00"
        peak_hours_data[hour_str] = count
        
    return PeakHoursResponse(peak_hours=peak_hours_data)

class CashFlowData(BaseModel):
    fecha: str
    ingresos: float

class CashFlowResponse(BaseModel):
    data: List[CashFlowData]

@router.get("/cash-flow", response_model=CashFlowResponse)
def get_cash_flow(
    periodo: Optional[str] = "mensual",
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene el flujo de caja sumando los ingresos.
    Agrupado según el periodo especificado: 'diario', 'semanal' o 'mensual'.
    """
    if current_user.rol != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para acceder a esta información"
        )
        
    if periodo not in ["diario", "semanal", "mensual"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El periodo debe ser 'diario', 'semanal' o 'mensual'"
        )

    dialect = session.bind.dialect.name
    
    # Adaptar la función de truncamiento de fecha según el motor
    if dialect == "sqlite":
        if periodo == "diario":
            date_expr = func.strftime('%Y-%m-%d', Pago.fecha_pago)
        elif periodo == "mensual":
            date_expr = func.strftime('%Y-%m', Pago.fecha_pago)
        else: # semanal
            date_expr = func.strftime('%Y-%W', Pago.fecha_pago)
    else:
        # PostgreSQL, MySQL, etc.
        if periodo == "diario":
            date_expr = func.date_trunc('day', Pago.fecha_pago)
        elif periodo == "mensual":
            date_expr = func.date_trunc('month', Pago.fecha_pago)
        else: # semanal
            date_expr = func.date_trunc('week', Pago.fecha_pago)
            
        # Para postgreSQL convertir la fecha truncada a string directamente
        date_expr = cast(date_expr, String)
        
    date_label = date_expr.label("fecha")
    
    # La tabla Pago actualmente no tiene una columna de 'estado', 
    # por lo que asumimos que todos los registros son exitosos.
    # Si en el futuro se añade, aquí se incluiría un .where(Pago.estado == "EXITOSO")
    query = (
        select(date_label, func.sum(Pago.monto).label("ingresos"))
        .group_by(date_label)
        .order_by(date_label)
    )
    
    results = session.exec(query).all()
    
    # Mapear los resultados numéricos de SQLAlchemy y limpiar el formato
    cash_flow_data = []
    for row in results:
        fecha_str = str(row.fecha) if row.fecha else ""
        
        # Si date_trunc (PG) retorna con hora '2026-07-01 00:00:00', limpiarlo
        if dialect != "sqlite" and fecha_str:
            if periodo == "mensual":
                fecha_str = fecha_str[:7] # 'YYYY-MM'
            elif periodo == "diario":
                fecha_str = fecha_str[:10] # 'YYYY-MM-DD'
            elif periodo == "semanal":
                fecha_str = fecha_str[:10] # El trunc de week da el primer dia de la semana
                
        cash_flow_data.append(CashFlowData(
            fecha=fecha_str,
            ingresos=float(row.ingresos) if row.ingresos else 0.0
        ))
        
    return CashFlowResponse(data=cash_flow_data)

class RetentionResponse(BaseModel):
    activos: int
    inactivos: int
    churn_rate_pct: float
    retention_rate_pct: float

@router.get("/retention", response_model=RetentionResponse)
def get_retention_metrics(
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Calcula la tasa de retención y la tasa de deserción (churn) basándose en 
    el estado de las membresías de los usuarios.
    """
    if current_user.rol != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para acceder a esta información"
        )
        
    # 1. Subconsulta: Contar cuantas membresías activas e inactivas tiene cada usuario
    # Estado "activa" suma 1 al active_count.
    # Estados "vencida" o "agotada" suman 1 al inactive_count.
    user_status_subq = (
        select(
            Membresia.usuario_id,
            func.sum(case((Membresia.estado == "activa", 1), else_=0)).label("active_count"),
            func.sum(case((Membresia.estado.in_(["vencida", "agotada"]), 1), else_=0)).label("inactive_count")
        )
        .group_by(Membresia.usuario_id)
        .subquery()
    )

    # 2. Consulta Principal: Clasificar a cada usuario de forma única basándose en la subconsulta
    # Activo = Tiene > 0 membresías activas.
    # Inactivo = Tiene 0 membresías activas pero > 0 membresías vencidas/agotadas.
    query = select(
        func.sum(case((user_status_subq.c.active_count > 0, 1), else_=0)).label("activos"),
        func.sum(case((
            (user_status_subq.c.active_count == 0) & (user_status_subq.c.inactive_count > 0), 1
        ), else_=0)).label("inactivos")
    )
    
    result = session.exec(query).first()
    
    activos = int(result.activos) if result and result.activos else 0
    inactivos = int(result.inactivos) if result and result.inactivos else 0
    total_socios = activos + inactivos
    
    # 3. Calcular porcentajes
    churn_rate = 0.0
    retention_rate = 0.0
    
    if total_socios > 0:
        churn_rate = (inactivos / total_socios) * 100.0
        retention_rate = (activos / total_socios) * 100.0
        
    return RetentionResponse(
        activos=activos,
        inactivos=inactivos,
        churn_rate_pct=round(churn_rate, 2),
        retention_rate_pct=round(retention_rate, 2)
    )

