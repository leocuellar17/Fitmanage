from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from app.core.auth import get_current_user
from app.models import Usuario
from app.core.mail import enviar_correo_async

router = APIRouter(
    prefix="/admin/notifications",
    tags=["Notifications"]
)

class TestEmailRequest(BaseModel):
    email: EmailStr
    nombre: str = "Usuario de Prueba"

@router.post("/test-email")
async def test_email(
    request: TestEmailRequest,
    current_user: Usuario = Depends(get_current_user)
):
    """
    Envía un correo de prueba usando la plantilla de bienvenida.
    """
    if current_user.rol != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores pueden enviar correos de prueba."
        )
        
    template_body = {
        "nombre": request.nombre,
        "plan": "Plan de Prueba",
        "qr_url": ""
    }
    
    await enviar_correo_async(
        email_to=request.email,
        subject="¡Bienvenido a FitManage! (Prueba)",
        template_name="bienvenida_qr.html",
        template_body=template_body
    )
    
    return {"message": f"Correo de prueba en proceso de envío a {request.email}"}
