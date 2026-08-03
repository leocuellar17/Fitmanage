import csv
import io
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from datetime import datetime

from app.database import get_session
from app.models import Pago, Membresia, Usuario, Plan
from app.core.auth import get_current_user

router = APIRouter(
    prefix="/admin/reports",
    tags=["Reports"]
)

@router.get("/export/cash-flow")
def export_cash_flow(
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Genera un archivo CSV con el historial de pagos y lo transmite mediante 
    StreamingResponse para no cargar todos los datos en memoria simultáneamente.
    """
    if current_user.rol != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para exportar esta información"
        )
        
    def iterfile():
        # Usamos StringIO como buffer temporal para cada línea del CSV
        stream = io.StringIO()
        writer = csv.writer(stream)
        
        # 1. Escribir encabezados
        writer.writerow(["Fecha de Pago", "Monto", "Método de Pago", "Nombre del Socio", "Plan Adquirido"])
        yield stream.getvalue()
        stream.seek(0)
        stream.truncate(0)

        # 2. Consultar base de datos con JOINs para obtener toda la información
        query = (
            select(Pago, Usuario, Plan)
            .join(Membresia, Pago.membresia_id == Membresia.id)
            .join(Usuario, Membresia.usuario_id == Usuario.id)
            .join(Plan, Membresia.plan_id == Plan.id)
            .order_by(Pago.fecha_pago.desc())
        )
        
        results = session.exec(query).all()
        
        # 3. Iterar sobre resultados y generar el CSV fila por fila (streaming real)
        for pago, usuario, plan in results:
            writer.writerow([
                pago.fecha_pago.strftime("%Y-%m-%d %H:%M:%S") if pago.fecha_pago else "",
                pago.monto,
                pago.metodo_pago,
                usuario.nombre,
                plan.nombre
            ])
            yield stream.getvalue()
            
            # Limpiar buffer para la siguiente iteración
            stream.seek(0)
            stream.truncate(0)
            
    headers = {
        "Content-Disposition": "attachment; filename=reporte_ingresos_fitmanage.csv"
    }
    
    return StreamingResponse(iterfile(), media_type="text/csv", headers=headers)
