import os
import logging
from pathlib import Path
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("fitmanage.mail")

# Determinar directorio de plantillas
BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_FOLDER = BASE_DIR / "templates" / "email"

conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME", "test@example.com"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD", ""),
    MAIL_FROM=os.getenv("MAIL_FROM", "test@example.com"),
    MAIL_PORT=int(os.getenv("MAIL_PORT", "587")),
    MAIL_SERVER=os.getenv("MAIL_SERVER", "smtp.gmail.com"),
    MAIL_STARTTLS=os.getenv("MAIL_STARTTLS", "True").lower() in ["true", "1", "yes"],
    MAIL_SSL_TLS=os.getenv("MAIL_SSL_TLS", "False").lower() in ["true", "1", "yes"],
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
    TEMPLATE_FOLDER=TEMPLATE_FOLDER
)

async def enviar_correo_async(email_to: str, subject: str, template_name: str, template_body: dict):
    """
    Envía un correo asíncrono capturando cualquier excepción para no bloquear procesos padres.
    """
    try:
        message = MessageSchema(
            subject=subject,
            recipients=[email_to],
            template_body=template_body,
            subtype=MessageType.html
        )
        
        fm = FastMail(conf)
        await fm.send_message(message, template_name=template_name)
        logger.info("[MAIL] Correo '%s' enviado a %s con éxito.", subject, email_to)
    except Exception as exc:
        logger.error("[MAIL] Error enviando correo a %s: %s", email_to, exc, exc_info=True)
