import os
from dotenv import load_dotenv
from sqlmodel import SQLModel, create_engine, Session

# Cargar variables de entorno
load_dotenv()

# Configuración de Base de Datos
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL no configurado. Configúralo en el archivo .env.")

# Instanciar el motor de la base de datos (con echo=True para monitoreo en desarrollo)
engine = create_engine(DATABASE_URL, echo=True)

def create_db_and_tables():
    """Crea las tablas en la base de datos PostgreSQL al iniciar la aplicación"""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Generador de sesión para inyección de dependencias en FastAPI"""
    with Session(engine) as session:
        yield session
