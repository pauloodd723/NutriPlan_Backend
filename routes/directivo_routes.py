"""
NUTRIPLAN - Rutas de directivo
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
from auth import require_role, hash_password
from schemas import CreateDirectivoRequest

router = APIRouter(prefix="/directivo", tags=["Directivo"])


@router.post("/crear-usuario")
async def crear_usuario(
    req: CreateDirectivoRequest,
    current_user=Depends(require_role("directivo")),
    db: Session = Depends(get_db)
):
    exists = db.execute(text("SELECT id FROM usuarios WHERE username = :u"), {"u": req.username}).fetchone()
    if exists:
        raise HTTPException(status_code=400, detail="Nombre de usuario ya existe")

    rol_nombre = req.rol_interno if req.rol_interno in ["directivo", "doctor"] else "doctor"
    rol = db.execute(text("SELECT id FROM roles WHERE nombre = :n"), {"n": rol_nombre}).fetchone()

    result = db.execute(text("""
        INSERT INTO usuarios (username, password_hash, rol_id, institucion_id, creado_por)
        VALUES (:u, :h, :r, :i, :c)
    """), {
        "u": req.username, "h": hash_password(req.password),
        "r": rol.id, "i": current_user.institucion_id, "c": current_user.id
    })
    db.commit()

    db.execute(text("INSERT INTO audit_log (usuario_id, accion, detalle) VALUES (:uid, 'CREAR_USUARIO', :d)"),
               {"uid": current_user.id, "d": f"Creó {req.username} como {rol_nombre}"})
    db.commit()
    return {"message": "Usuario creado", "user_id": result.lastrowid, "rol": rol_nombre}


@router.get("/usuarios")
async def usuarios_mi_institucion(
    current_user=Depends(require_role("directivo")),
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT u.id, u.username, u.nombre_display, u.email, u.identificacion,
               r.nombre as rol, u.activo, u.created_at, u.ultimo_login,
               u.terminos_aceptados, u.firma_imagen IS NOT NULL as tiene_firma
        FROM usuarios u JOIN roles r ON u.rol_id = r.id
        WHERE u.institucion_id = :inst AND r.nombre IN ('doctor','directivo')
        ORDER BY u.created_at DESC
    """), {"inst": current_user.institucion_id}).fetchall()
    return [dict(r._mapping) for r in rows]


@router.put("/usuarios/{user_id}/estado")
async def toggle_estado(
    user_id: int,
    current_user=Depends(require_role("directivo")),
    db: Session = Depends(get_db)
):
    db.execute(text("""
        UPDATE usuarios SET activo = NOT activo
        WHERE id = :uid AND institucion_id = :inst
    """), {"uid": user_id, "inst": current_user.institucion_id})
    db.commit()
    return {"message": "Estado actualizado"}
