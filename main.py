"""
NUTRIPLAN - API Principal
Correr: uvicorn main:app --reload --port 8000
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from config import ALLOWED_ORIGINS
from database import inicializar_base_de_datos, get_db
from auth import get_current_user

from routes.auth_routes      import router as auth_router
from routes.admin_routes     import router as admin_router
from routes.directivo_routes import router as directivo_router
from routes.pacientes_routes import router as pacientes_router
from routes.planes_routes    import router as planes_router

# ── Inicializar BD al arrancar ─────────────────────────────
inicializar_base_de_datos()

# ── App ────────────────────────────────────────────────────
app = FastAPI(
    title="NutriPlan API",
    version="1.0.0",
    description="Sistema de planes nutricionales para prediabetes"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(directivo_router)
app.include_router(pacientes_router)
app.include_router(planes_router)

# ── Raíz y perfil ──────────────────────────────────────────
@app.get("/")
async def root():
    return {"message": "NutriPlan API v1.0"}

@app.get("/me")
async def me(current_user=Depends(get_current_user)):
    return {
        "id":             current_user.id,
        "username":       current_user.username,
        "rol":            current_user.rol,
        "institucion_id": current_user.institucion_id,
    }
