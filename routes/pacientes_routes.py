"""
NUTRIPLAN - Rutas de pacientes (con identificación y filtros)
"""
import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional

from database import get_db
from auth import require_role
from schemas import PacienteCreate, PacienteUpdate

router = APIRouter(prefix="/pacientes", tags=["Pacientes"])


@router.post("")
async def crear_paciente(
    req: PacienteCreate,
    current_user=Depends(require_role("doctor", "directivo")),
    db: Session = Depends(get_db)
):
    imc = None
    if req.peso_kg and req.estatura_cm:
        imc = round(req.peso_kg / ((req.estatura_cm / 100) ** 2), 2)

    result = db.execute(text("""
        INSERT INTO pacientes (
            doctor_id, institucion_id, identificacion, email,
            nombre, edad, sexo_biologico, peso_kg, estatura_cm, imc,
            nivel_actividad, objetivo_principal, comidas_por_dia,
            glucosa_ayunas, hba1c, medicamentos
        ) VALUES (
            :doc_id, :inst_id, :ident, :email,
            :nombre, :edad, :sexo, :peso, :estatura, :imc,
            :actividad, :objetivo, :comidas, :glucosa, :hba1c, :medicamentos
        )
    """), {
        "doc_id": current_user.id, "inst_id": current_user.institucion_id,
        "ident": req.identificacion, "email": req.email,
        "nombre": req.nombre, "edad": req.edad, "sexo": req.sexo_biologico,
        "peso": req.peso_kg, "estatura": req.estatura_cm, "imc": imc,
        "actividad": req.nivel_actividad, "objetivo": req.objetivo_principal,
        "comidas": req.comidas_por_dia, "glucosa": req.glucosa_ayunas,
        "hba1c": req.hba1c, "medicamentos": req.medicamentos,
    })
    pid = result.lastrowid

    for c in (req.condiciones or []):
        db.execute(text("INSERT INTO condiciones_medicas_paciente (paciente_id, condicion) VALUES (:pid, :c)"),
                   {"pid": pid, "c": c})

    db.execute(text("""
        INSERT INTO preferencias_paciente
            (paciente_id, tipo_alimentacion, restricciones, presupuesto, notas_adicionales, alimentos_favoritos)
        VALUES (:pid, :tipo, :res, :pres, :notas, :fav)
    """), {
        "pid": pid, "tipo": req.tipo_alimentacion,
        "res": json.dumps(req.restricciones or []),
        "pres": req.presupuesto, "notas": req.notas_adicionales, "fav": req.alimentos_favoritos,
    })
    db.commit()
    return {"paciente_id": pid, "imc": imc}


@router.get("")
async def listar_pacientes(
    identificacion: Optional[str] = Query(None, description="Filtrar por cédula del paciente"),
    nombre: Optional[str] = Query(None, description="Filtrar por nombre"),
    doctor_email: Optional[str] = Query(None, description="Filtrar por email del doctor"),
    current_user=Depends(require_role("doctor", "directivo", "admin")),
    db: Session = Depends(get_db)
):
    # Base según rol
    if current_user.rol == "doctor":
        base = "SELECT * FROM v_pacientes_resumen WHERE doctor_username = :u"
        params = {"u": current_user.username}
    elif current_user.rol == "directivo":
        base = """
            SELECT vpr.* FROM v_pacientes_resumen vpr
            JOIN usuarios u ON vpr.doctor_username = u.username
            WHERE u.institucion_id = :inst
        """
        params = {"inst": current_user.institucion_id}
    else:
        base = "SELECT * FROM v_pacientes_resumen WHERE 1=1"
        params = {}

    # Filtros adicionales
    if identificacion:
        base += " AND identificacion LIKE :ident"
        params["ident"] = f"%{identificacion}%"
    if nombre:
        base += " AND paciente LIKE :nom"
        params["nom"] = f"%{nombre}%"
    if doctor_email:
        base += " AND doctor_email LIKE :demail"
        params["demail"] = f"%{doctor_email}%"

    rows = db.execute(text(base + " ORDER BY created_at DESC"), params).fetchall()
    return [dict(r._mapping) for r in rows]


@router.get("/{paciente_id}")
async def obtener_paciente(
    paciente_id: int,
    current_user=Depends(require_role("doctor", "directivo", "admin")),
    db: Session = Depends(get_db)
):
    p = db.execute(text("""
        SELECT p.*, pr.tipo_alimentacion, pr.restricciones, pr.presupuesto,
               pr.notas_adicionales, pr.alimentos_favoritos,
               u.nombre_display as doctor_nombre, u.email as doctor_email,
               u.identificacion as doctor_identificacion, u.firma_imagen as doctor_firma
        FROM pacientes p
        LEFT JOIN preferencias_paciente pr ON p.id = pr.paciente_id
        JOIN usuarios u ON p.doctor_id = u.id
        WHERE p.id = :pid
    """), {"pid": paciente_id}).fetchone()

    if not p:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    conds = db.execute(text(
        "SELECT condicion FROM condiciones_medicas_paciente WHERE paciente_id = :pid"
    ), {"pid": paciente_id}).fetchall()

    result = dict(p._mapping)
    result["condiciones"] = [c.condicion for c in conds]
    try:
        result["restricciones"] = json.loads(result.get("restricciones") or "[]")
    except Exception:
        result["restricciones"] = []
    return result


@router.put("/{paciente_id}")
async def actualizar_paciente(
    paciente_id: int,
    req: PacienteUpdate,
    current_user=Depends(require_role("doctor", "directivo")),
    db: Session = Depends(get_db)
):
    sets, params = [], {"pid": paciente_id}
    field_map = {
        "identificacion": "identificacion", "email": "email",
        "nombre": "nombre", "edad": "edad",
        "peso_kg": "peso_kg", "estatura_cm": "estatura_cm",
        "nivel_actividad": "nivel_actividad", "objetivo_principal": "objetivo_principal",
        "glucosa_ayunas": "glucosa_ayunas", "hba1c": "hba1c", "medicamentos": "medicamentos",
    }
    for field, col in field_map.items():
        val = getattr(req, field)
        if val is not None:
            sets.append(f"{col} = :{field}")
            params[field] = val

    # Recalcular IMC si cambia peso o estatura
    if req.peso_kg or req.estatura_cm:
        existing = db.execute(text("SELECT peso_kg, estatura_cm FROM pacientes WHERE id = :pid"), {"pid": paciente_id}).fetchone()
        w = req.peso_kg or existing.peso_kg
        h = req.estatura_cm or existing.estatura_cm
        if w and h:
            imc = round(w / ((h / 100) ** 2), 2)
            sets.append("imc = :imc"); params["imc"] = imc

    if sets:
        db.execute(text(f"UPDATE pacientes SET {', '.join(sets)} WHERE id = :pid"), params)
        db.commit()
    return {"message": "Paciente actualizado"}


@router.get("/{paciente_id}/planes")
async def planes_del_paciente(
    paciente_id: int,
    current_user=Depends(require_role("doctor", "directivo", "admin")),
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT id, calorias_estimadas, carbohidratos_g, proteinas_g, grasas_g,
               version, created_at, observaciones
        FROM planes_nutricionales
        WHERE paciente_id = :pid ORDER BY created_at DESC
    """), {"pid": paciente_id}).fetchall()
    return [dict(r._mapping) for r in rows]
