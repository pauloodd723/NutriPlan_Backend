# 🌿 NutriPlan — Backend

> API REST para el sistema de planes nutricionales clínicos para prediabetes.  
> Construido con **Python + FastAPI + MySQL**. Motor nutricional propio basado en guías ADA 2024 y OMS.

---

## 📚 Documentación

| Documento | Descripción |
|-----------|-------------|
| 📘 [Manual de Usuario](#) | Guía completa para Admin, Directivo y Doctor |
| 📗 [Manual de Requerimientos](#) | Especificación técnica del sistema |
| 📙 [Manual de Datos](#) | Modelo de base de datos completo |

> ⬆️ Reemplaza los `#` con los enlaces reales a tus documentos una vez los publiques.

---

## 🗂️ Estructura del proyecto

```
nutriplan_backend/
├── main.py                  ← Entrada principal, registra routers e inicializa la BD
├── config.py                ← Variables de entorno: BD, JWT, CORS
├── database.py              ← Conexión SQLAlchemy + inicialización automática del SQL
├── auth.py                  ← JWT, bcrypt, get_current_user, require_role
├── schemas.py               ← Modelos Pydantic (validación de entrada/salida)
├── nutriplan_engine.py      ← Motor clínico de generación de planes (sin IA externa)
├── pdf_generator.py         ← Generación de PDF con ReportLab
├── nutriplan_db.sql         ← Esquema completo de base de datos
├── requirements.txt
├── .env.example
└── routes/
    ├── auth_routes.py       ← /auth/login, /validar-token, /registro-con-token, /perfil, /firma
    ├── admin_routes.py      ← /admin/tokens, /estadisticas, /instituciones, /usuarios
    ├── directivo_routes.py  ← /directivo/crear-usuario, /usuarios, /estado
    ├── pacientes_routes.py  ← /pacientes CRUD con filtros
    └── planes_routes.py     ← /generar-plan, /planes/{id}/pdf, /historial/planes
```

---

## ⚙️ Requisitos

- Python **3.10+**
- MySQL **8.0+**
- pip

---

## 🚀 Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/nutriplan-backend.git
cd nutriplan-backend
```

### 2. Crear y activar entorno virtual

```bash
# Crear
python -m venv venv

# Activar — Windows
venv\Scripts\activate

# Activar — Mac/Linux
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
cp .env.example .env
```

Edita `.env` con tus datos:

```env
DATABASE_URL=mysql+pymysql://root:TU_PASSWORD@localhost/nutriplan_db
SECRET_KEY=nutriplan2025
```

> ⚠️ **Cambia `SECRET_KEY` por una cadena aleatoria en producción.**

### 5. Iniciar el servidor

```bash
uvicorn main:app --reload --port 8000
```

Al iniciar, verás:

```
✅ Base de datos inicializada correctamente
INFO:     Uvicorn running on http://127.0.0.1:8000
```

> La base de datos se crea y configura **automáticamente** al primer arranque usando `nutriplan_db.sql`.

---

## 🔑 Credenciales iniciales

| Campo | Valor |
|-------|-------|
| Usuario | `admin` |
| Contraseña | `admin123` |

> ⚠️ Cambiar la contraseña inmediatamente después del primer ingreso.

---

## 📡 API Endpoints principales

| Método | Ruta | Descripción | Rol |
|--------|------|-------------|-----|
| POST | `/auth/login` | Autenticación | Público |
| POST | `/auth/registro-con-token` | Crear directivo con token | Público |
| POST | `/admin/tokens/generar` | Generar token de acceso | Admin |
| GET | `/admin/estadisticas` | Estadísticas globales | Admin |
| POST | `/directivo/crear-usuario` | Crear doctor/directivo | Directivo |
| POST | `/pacientes` | Registrar paciente | Doctor |
| POST | `/generar-plan/{id}` | Generar plan nutricional | Doctor |
| GET | `/planes/{id}/pdf` | Descargar PDF del plan | Doctor |
| GET | `/historial/planes` | Historial con filtros | Todos |

📖 Documentación interactiva completa: `http://localhost:8000/docs`

---

## 🏗️ Tecnologías

| Librería | Versión | Uso |
|----------|---------|-----|
| FastAPI | 0.115.0 | Framework web principal |
| SQLAlchemy | 2.0.35 | ORM para MySQL |
| bcrypt | 4.2.0 | Cifrado de contraseñas |
| python-jose | 3.3.0 | Tokens JWT |
| ReportLab | 4.2.2 | Generación de PDFs |
| PyMySQL | 1.1.1 | Conector MySQL |

---

## 🔗 Repositorio del Frontend

➡️ [https://github.com/pauloodd723/NutriPlan_Frontend.git](#) — React + Vite

---

## 📄 Licencia

Proyecto académico / institucional. Ver términos con el administrador del sistema.
