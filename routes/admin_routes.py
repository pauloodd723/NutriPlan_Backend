"""
NUTRIPLAN - Rutas de administrador
Tokens, instituciones, usuarios, estadísticas
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta

from database import get_db
from auth import require_role, generate_access_token
from schemas import TokenGenerarRequest, InstitucionCreate

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/tokens/generar")
async def generar_token(
    req: TokenGenerarRequest,
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    nuevo_token = generate_access_token(40)
    expiracion = datetime.utcnow() + timedelta(days=req.dias_expiracion)

    db.execute(text("""
        INSERT INTO tokens_acceso (token, institucion_id, generado_por, fecha_expiracion)
        VALUES (:token, :inst_id, :gen_por, :exp)
    """), {
        "token": nuevo_token,
        "inst_id": req.institucion_id,
        "gen_por": current_user.id,
        "exp": expiracion
    })
    db.commit()

    return {"token": nuevo_token, "expira": expiracion.isoformat()}


@router.get("/tokens")
async def listar_tokens(
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    rows = db.execute(
        text("SELECT * FROM v_tokens_resumen ORDER BY created_at DESC")
    ).fetchall()
    return [dict(r._mapping) for r in rows]


@router.get("/usuarios")
async def listar_usuarios(
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT u.id, u.username, r.nombre as rol,
               i.nombre as institucion, u.activo,
               u.created_at, u.ultimo_login
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.id
        LEFT JOIN instituciones i ON u.institucion_id = i.id
        ORDER BY u.created_at DESC
    """)).fetchall()
    return [dict(r._mapping) for r in rows]


@router.post("/instituciones")
async def crear_institucion(
    req: InstitucionCreate,
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    result = db.execute(text("""
        INSERT INTO instituciones (nombre, nit, ciudad)
        VALUES (:nombre, :nit, :ciudad)
    """), {"nombre": req.nombre, "nit": req.nit, "ciudad": req.ciudad})
    db.commit()
    return {"id": result.lastrowid, "nombre": req.nombre}


@router.get("/instituciones")
async def listar_instituciones(
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    rows = db.execute(
        text("SELECT * FROM instituciones WHERE activa = TRUE")
    ).fetchall()
    return [dict(r._mapping) for r in rows]


@router.get("/estadisticas")
async def estadisticas_admin(
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    def count(query):
        return db.execute(text(query)).fetchone().c

    return {
        "total_usuarios":   count("SELECT COUNT(*) as c FROM usuarios WHERE activo=TRUE"),
        "total_directivos": count("SELECT COUNT(*) as c FROM usuarios u JOIN roles r ON u.rol_id=r.id WHERE r.nombre='directivo' AND u.activo=TRUE"),
        "total_doctores":   count("SELECT COUNT(*) as c FROM usuarios u JOIN roles r ON u.rol_id=r.id WHERE r.nombre='doctor' AND u.activo=TRUE"),
        "total_pacientes":  count("SELECT COUNT(*) as c FROM pacientes WHERE activo=TRUE"),
        "total_planes":     count("SELECT COUNT(*) as c FROM planes_nutricionales"),
        "tokens_activos":   count("SELECT COUNT(*) as c FROM tokens_acceso WHERE usado=FALSE AND (fecha_expiracion IS NULL OR fecha_expiracion > NOW())"),
        "instituciones":    count("SELECT COUNT(*) as c FROM instituciones WHERE activa=TRUE"),
    }
