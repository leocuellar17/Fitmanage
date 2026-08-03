# FitManage 🏋️‍♂️💻

**FitManage** es un sistema de gestión integral para gimnasios de alto rendimiento. Consta de una potente API Backend construida con FastAPI y Python, y una interfaz de administración (SPA) integrada, diseñada para ofrecer una experiencia fluida, rápida y moderna bajo el concepto de "Kinetic High-Performance".

Este proyecto está diseñado para propietarios de gimnasios y coaches de rendimiento que requieren procesar y visualizar datos densos de manera eficiente, sin sacrificar el estilo ni la usabilidad.

---

## 🚀 Características Principales

### 🛠 Backend API
- **Gestión de Usuarios (Socios):** Registro, actualización y control de usuarios.
- **Gestión de Planes y Membresías:** Creación de planes de entrenamiento (con límites de duración y/o clases) y asignación a usuarios, controlando su vigencia.
- **Control de Acceso con QR (Check-In):** Cada usuario recibe un token QR seguro (encriptado) que permite validar su asistencia al gimnasio de manera instantánea.
- **Pagos y Facturación:** Registro de transacciones monetarias según el método de pago utilizado.
- **Tareas Programadas (Jobs):** Integración nativa con `APScheduler` para ejecutar tareas recurrentes y procesos en segundo plano.
- **Notificaciones por Correo:** Envío automatizado de correos transaccionales usando `FastAPI-Mail` y plantillas de `Jinja2` (e.g., Bienvenida con QR, Alertas de vencimiento de membresía, Comprobantes de pago).
- **Reportes y Analíticas:** Endpoints especializados en generar métricas, reportes de asistencia y análisis del gimnasio.
- **Seguridad (Auth & JWT):** Autenticación y autorización para proteger las rutas. En el arranque de la aplicación se inicializa automáticamente un usuario "Superadmin".

### 🎨 Frontend / Interfaz SPA
La interfaz visual es servida directamente por FastAPI (a través del archivo `index.html`) y sigue un estricto manual de marca y diseño:
- **Tema:** Dark Mode - *Corporate / Modern* infundido con contrastes altos para evitar fatiga visual en el ambiente del gimnasio.
- **Colores:** Deep Charcoal para fondos, Vivid Sulphur para llamadas a la acción primarias (CTAs), Steel Grey y Sky Blue para datos secundarios.
- **Tipografía:** *Montserrat* (Headlines) para una presencia fuerte y atlética, e *Inter* (Cuerpo de texto) para facilitar la lectura rápida de listas densas y tablas.
- **Componentes Reactivos:** Uso de pill-badges para indicadores de estado (Activo/Vencido), barras de progreso con gradientes dinámicos y un espaciado modular fluido (Fluid Grid).

---

## 🏗 Arquitectura y Estructura del Proyecto

El proyecto está diseñado bajo una arquitectura modular usando FastAPI:

```text
FitManage/
│
├── app/
│   ├── core/                  # Configuraciones centrales y seguridad (Auth, config, etc.)
│   ├── routers/               # Controladores de la API separados por dominio
│   │   ├── auth.py            # Login y tokens JWT
│   │   ├── usuarios.py        # Rutas CRUD para usuarios
│   │   ├── planes.py          # Rutas CRUD para planes de membresía
│   │   ├── membresias.py      # Gestión del ciclo de vida de membresías
│   │   ├── checkin.py         # Lógica de lectura y validación de QR
│   │   ├── pagos.py           # Registro de transacciones
│   │   ├── jobs.py            # Rutas y configuración de tareas programadas (APScheduler)
│   │   ├── notifications.py   # Gestión de envíos de email
│   │   ├── analytics.py       # Endpoints de estadísticas visuales
│   │   └── reports.py         # Descarga y generación de informes
│   │
│   ├── templates/
│   │   └── email/             # Plantillas HTML (Jinja2) para notificaciones
│   │       ├── bienvenida_qr.html
│   │       ├── alerta_vencimiento.html
│   │       └── comprobante_pago.html
│   │
│   ├── main.py                # Punto de entrada de FastAPI, ciclo de vida y middlewares
│   ├── models.py              # Definición de esquemas Pydantic y modelos SQLModel
│   ├── crud.py                # Lógica de acceso a base de datos (Data Access Layer)
│   └── database.py            # Conexión con PostgreSQL y configuración del engine
│
├── .env                       # Variables de entorno (no versionado, requiere crearse)
├── .gitignore                 # Archivos ignorados en git
├── database.db                # BD SQLite local (usada para desarrollo si no hay Postgres)
├── DesignFitManage.md         # Documentación del Design System (UI/UX)
├── index.html                 # SPA Dashboard que consume la API (Dashboard Administrativo)
└── requirements.txt           # Dependencias de Python
```

---

## 🗄️ Modelos de Base de Datos (SQLModel)

El proyecto utiliza `SQLModel` (que une `SQLAlchemy` y `Pydantic`) para su capa de datos. Las entidades clave son:

1. **Usuario:** Representa tanto a socios como a administradores. Incluye nombre, email, teléfono, rol y su `qr_token` generado de manera segura.
2. **Plan:** Representa los paquetes disponibles en el gimnasio (nombre, precio, duración en días, límite de clases).
3. **Membresía:** Relaciona a un `Usuario` con un `Plan`. Maneja los estados `ACTIVA`, `VENCIDA`, `CANCELADA`, `AGOTADA`. Incluye control de clases restantes y fechas de validez.
4. **Pago:** Registro histórico de pagos asociados a una membresía en particular.
5. **Asistencia (Check-In):** Registro inmutable generado cada vez que un usuario valida su QR en la entrada.

---

## ⚙️ Stack Tecnológico

- **Framework:** FastAPI (Python 3.10+)
- **Base de Datos ORM:** SQLModel (SQLAlchemy)
- **Base de Datos Engine:** PostgreSQL (a través de `psycopg2-binary`).
- **Autenticación:** JWT con `python-jose` y hashing `passlib[bcrypt]`.
- **Encriptación Avanzada:** `cryptography` (Para ofuscación de tokens QR).
- **Background Jobs:** `APScheduler` (para cronjobs como verificar membresías vencidas).
- **Mailing:** `fastapi-mail` + `Jinja2`.
- **Servidor ASGI:** `uvicorn[standard]`.
- **Frontend SPA:** HTML/CSS/JS (Vanilla y moderno) inyectado mediante `index.html`.

---

## 🛠 Instalación y Configuración

Sigue estos pasos para correr el proyecto localmente.

### 1. Clonar el repositorio
```bash
git clone <tu-repositorio>
cd FitManage
```

### 2. Crear y activar entorno virtual
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Variables de Entorno (`.env`)
Debes crear un archivo `.env` en la raíz del proyecto. Este archivo contiene la configuración crítica.

```env
# Ejemplo de archivo .env
DATABASE_URL=postgresql://user:password@localhost:5432/fitmanage
# Si quieres usar SQLite para pruebas locales rápido:
# DATABASE_URL=sqlite:///database.db

SECRET_KEY=tu_secreto_super_seguro_jwt
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Credenciales del SuperAdmin por defecto
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123

# Configuración de Correo (SMTP)
MAIL_USERNAME=tu_correo@gmail.com
MAIL_PASSWORD=tu_password_de_aplicacion
MAIL_FROM=tu_correo@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_STARTTLS=True
MAIL_SSL_TLS=False
```

### 5. Ejecutar la Aplicación
```bash
uvicorn app.main:app --reload
```

---

## 🌐 Endpoints Principales y Uso

Al levantar el servidor, puedes acceder a:

- **Dashboard SPA Administrativo:** [http://localhost:8000/](http://localhost:8000/)
- **Documentación Swagger UI (Interactive API):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Documentación ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Flujo de Vida de la Aplicación (Lifespan)
Cuando ejecutas Uvicorn, FastAPI ejecuta un ciclo asíncrono (`lifespan`) donde automáticamente:
1. Crea las tablas de la BD si no existen (`create_db_and_tables`).
2. Verifica e inserta el usuario *Superadmin* (definido en el `.env`).
3. Registra y arranca el `APScheduler` para el manejo de tareas de fondo.
4. Apaga el `APScheduler` ordenadamente al detener el servidor.

---

## 🎨 Sistema de Diseño (UI/UX)
Toda la lógica visual de nuestro dashboard en `index.html` obedece a las reglas dictadas en `DesignFitManage.md`. 
El enfoque prioriza:
- Densidad compacta (Dashboard estilo data-heavy).
- Formas *Substanciales* (Radios de borde definidos, tarjetas elevadas).
- Tonalidades dinámicas que varían del modo oscuro. 

Para modificar el frontend, edita los estilos nativos y la estructura ubicada en `index.html`.

---
**Desarrollado para la excelencia y el alto rendimiento.** 🚀
