"""
NUTRIPLAN - Rutas de autenticación
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime

from database import get_db
from auth import hash_password, verify_password, create_access_token, get_current_user
from schemas import TokenRequest, CreateUserWithToken, PerfilUpdate, FirmaUpdate

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.execute(text("""
        SELECT u.id, u.username, u.password_hash, r.nombre as rol, u.activo,
               u.nombre_display, u.email, u.identificacion, u.firma_imagen,
               u.terminos_aceptados
        FROM usuarios u JOIN roles r ON u.rol_id = r.id
        WHERE u.username = :username
    """), {"username": form_data.username}).fetchone()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    if not user.activo:
        raise HTTPException(status_code=403, detail="Cuenta desactivada")

    db.execute(text("UPDATE usuarios SET ultimo_login = NOW() WHERE id = :uid"), {"uid": user.id})
    db.commit()

    token = create_access_token({"sub": user.id, "rol": user.rol, "username": user.username})
    return {
        "access_token":       token,
        "token_type":         "bearer",
        "rol":                user.rol,
        "username":           user.username,
        "user_id":            user.id,
        "nombre_display":     user.nombre_display,
        "email":              user.email,
        "identificacion":     user.identificacion,
        "tiene_firma":        bool(user.firma_imagen),
        "terminos_aceptados": bool(user.terminos_aceptados),
    }


@router.post("/validar-token")
async def validar_token(req: TokenRequest, db: Session = Depends(get_db)):
    row = db.execute(text("""
        SELECT id, usado, fecha_expiracion, institucion_id
        FROM tokens_acceso WHERE token = :token
    """), {"token": req.token}).fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Token no encontrado")
    if row.usado:
        raise HTTPException(status_code=400, detail="Token ya utilizado")
    if row.fecha_expiracion and row.fecha_expiracion < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Token expirado")
    return {"valido": True, "institucion_id": row.institucion_id}


@router.post("/registro-con-token")
async def registro_con_token(req: CreateUserWithToken, db: Session = Depends(get_db)):
    if not req.terminos_aceptados:
        raise HTTPException(status_code=400, detail="Debe aceptar los términos y condiciones")

    row = db.execute(text("""
        SELECT id, usado, fecha_expiracion, institucion_id
        FROM tokens_acceso WHERE token = :token
    """), {"token": req.token}).fetchone()

    if not row or row.usado:
        raise HTTPException(status_code=400, detail="Token inválido o ya usado")
    if row.fecha_expiracion and row.fecha_expiracion < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Token expirado")

    exists = db.execute(text("SELECT id FROM usuarios WHERE username = :u"), {"u": req.username}).fetchone()
    if exists:
        raise HTTPException(status_code=400, detail="Nombre de usuario ya existe")

    rol = db.execute(text("SELECT id FROM roles WHERE nombre = 'directivo'")).fetchone()
    hashed = hash_password(req.password)

    result = db.execute(text("""
        INSERT INTO usuarios (username, password_hash, rol_id, institucion_id, terminos_aceptados, terminos_fecha)
        VALUES (:u, :h, :r, :i, TRUE, NOW())
    """), {"u": req.username, "h": hashed, "r": rol.id, "i": row.institucion_id})
    new_id = result.lastrowid

    db.execute(text("""
        UPDATE tokens_acceso SET usado = TRUE, usado_por_usuario_id = :uid WHERE id = :tid
    """), {"uid": new_id, "tid": row.id})
    db.commit()
    return {"message": "Directivo creado", "user_id": new_id}


# ── Perfil del usuario ─────────────────────────────────────

@router.get("/perfil")
async def get_perfil(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.execute(text("""
        SELECT id, username, nombre_display, email, identificacion,
               firma_imagen, terminos_aceptados, terminos_fecha
        FROM usuarios WHERE id = :uid
    """), {"uid": current_user.id}).fetchone()
    d = dict(row._mapping)
    d["tiene_firma"] = bool(d.get("firma_imagen"))
    if not d["tiene_firma"]:
        d.pop("firma_imagen", None)
    return d


@router.put("/perfil")
async def update_perfil(req: PerfilUpdate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    sets, params = [], {"uid": current_user.id}
    if req.nombre_display is not None:
        sets.append("nombre_display = :nd"); params["nd"] = req.nombre_display
    if req.email is not None:
        sets.append("email = :email"); params["email"] = req.email
    if req.identificacion is not None:
        sets.append("identificacion = :ident"); params["ident"] = req.identificacion
    if sets:
        db.execute(text(f"UPDATE usuarios SET {', '.join(sets)} WHERE id = :uid"), params)
        db.commit()
    return {"message": "Perfil actualizado"}


@router.put("/firma")
async def guardar_firma(req: FirmaUpdate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    if not req.terminos_aceptados:
        raise HTTPException(status_code=400, detail="Debe aceptar los términos y condiciones para guardar la firma")
    if not req.firma_imagen or len(req.firma_imagen) < 100:
        raise HTTPException(status_code=400, detail="Firma inválida")

    db.execute(text("""
        UPDATE usuarios
        SET firma_imagen = :firma, terminos_aceptados = TRUE, terminos_fecha = NOW()
        WHERE id = :uid
    """), {"firma": req.firma_imagen, "uid": current_user.id})
    db.commit()
    return {"message": "Firma guardada correctamente"}


@router.get("/firma")
async def get_firma(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.execute(text("SELECT firma_imagen FROM usuarios WHERE id = :uid"), {"uid": current_user.id}).fetchone()
    if not row or not row.firma_imagen:
        raise HTTPException(status_code=404, detail="Sin firma registrada")
    return {"firma_imagen": row.firma_imagen}
