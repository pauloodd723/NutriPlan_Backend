"""
NUTRIPLAN - Rutas de planes + descarga PDF
"""
import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
import io

from database import get_db
from auth import require_role
from nutriplan_engine import generar_plan_completo, formatear_plan_texto
from pdf_generator import generar_pdf_plan

router = APIRouter(tags=["Planes"])


@router.post("/generar-plan/{paciente_id}")
async def generar_plan_nutricional(
    paciente_id: int,
    current_user=Depends(require_role("doctor", "directivo")),
    db: Session = Depends(get_db)
):
    paciente = db.execute(text("""
        SELECT p.*, pr.tipo_alimentacion, pr.restricciones, pr.presupuesto,
               pr.notas_adicionales, pr.alimentos_favoritos
        FROM pacientes p
        LEFT JOIN preferencias_paciente pr ON p.id = pr.paciente_id
        WHERE p.id = :pid
    """), {"pid": paciente_id}).fetchone()

    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    condiciones = [c.condicion for c in db.execute(text(
        "SELECT condicion FROM condiciones_medicas_paciente WHERE paciente_id = :pid"
    ), {"pid": paciente_id}).fetchall()]

    restricciones = []
    if paciente.restricciones:
        try:
            restricciones = json.loads(paciente.restricciones)
        except Exception:
            pass

    ultima = db.execute(text(
        "SELECT MAX(version) as v FROM planes_nutricionales WHERE paciente_id = :pid"
    ), {"pid": paciente_id}).fetchone()
    nueva_version = (ultima.v or 0) + 1

    try:
        plan_data = generar_plan_completo(
            nombre=paciente.nombre, edad=paciente.edad,
            sexo=paciente.sexo_biologico,
            peso=float(paciente.peso_kg), estatura=float(paciente.estatura_cm),
            nivel_actividad=paciente.nivel_actividad,
            objetivo=paciente.objetivo_principal,
            comidas_por_dia=paciente.comidas_por_dia,
            glucosa_ayunas=float(paciente.glucosa_ayunas) if paciente.glucosa_ayunas else None,
            hba1c=float(paciente.hba1c) if paciente.hba1c else None,
            condiciones=condiciones, tipo_alimentacion=paciente.tipo_alimentacion,
            restricciones=restricciones, presupuesto=paciente.presupuesto,
            medicamentos=paciente.medicamentos, notas=paciente.notas_adicionales,
            alimentos_favoritos=paciente.alimentos_favoritos,
        )

        contenido = formatear_plan_texto(plan_data)
        macros    = plan_data["resumen_clinico"]["distribucion_macros"]
        calorias  = plan_data["resumen_clinico"]["calorias_diarias"]

        result = db.execute(text("""
            INSERT INTO planes_nutricionales
                (paciente_id, doctor_id, contenido_plan, calorias_estimadas,
                 carbohidratos_g, proteinas_g, grasas_g, version)
            VALUES (:pid, :did, :plan, :cal, :carb, :prot, :gras, :ver)
        """), {
            "pid": paciente_id, "did": current_user.id, "plan": contenido,
            "cal": calorias, "carb": macros["carbohidratos_g"],
            "prot": macros["proteinas_g"], "gras": macros["grasas_g"],
            "ver": nueva_version,
        })
        plan_id = result.lastrowid

        db.execute(text("""
            INSERT INTO sesiones_consulta (paciente_id, doctor_id, plan_id)
            VALUES (:pid, :did, :pid2)
        """), {"pid": paciente_id, "did": current_user.id, "pid2": plan_id})
        db.commit()

        return {
            "plan_id": plan_id, "contenido": contenido,
            "version": nueva_version, "calorias_estimadas": calorias,
            "carbohidratos_g": macros["carbohidratos_g"],
            "proteinas_g": macros["proteinas_g"], "grasas_g": macros["grasas_g"],
            "resumen_clinico": plan_data["resumen_clinico"],
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/planes/{plan_id}")
async def obtener_plan(
    plan_id: int,
    current_user=Depends(require_role("doctor", "directivo", "admin")),
    db: Session = Depends(get_db)
):
    plan = db.execute(text("""
        SELECT pl.*, pa.nombre as paciente_nombre, pa.identificacion as paciente_identificacion,
               pa.email as paciente_email,
               u.username as doctor_username, u.nombre_display as doctor_nombre,
               u.email as doctor_email, u.identificacion as doctor_identificacion,
               u.firma_imagen as doctor_firma,
               i.nombre as institucion
        FROM planes_nutricionales pl
        JOIN pacientes pa ON pl.paciente_id = pa.id
        JOIN usuarios u   ON pl.doctor_id   = u.id
        LEFT JOIN instituciones i ON pa.institucion_id = i.id
        WHERE pl.id = :pid
    """), {"pid": plan_id}).fetchone()

    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")

    d = dict(plan._mapping)
    d["tiene_firma_doctor"] = bool(d.get("doctor_firma"))
    d.pop("doctor_firma", None)   # no exponer en JSON
    return d


@router.get("/planes/{plan_id}/pdf")
async def descargar_pdf(
    plan_id: int,
    current_user=Depends(require_role("doctor", "directivo", "admin")),
    db: Session = Depends(get_db)
):
    """Genera y descarga el PDF del plan nutricional."""
    plan = db.execute(text("""
        SELECT pl.*, pa.nombre as paciente_nombre,
               pa.identificacion as paciente_identificacion,
               u.nombre_display as doctor_nombre,
               u.email as doctor_email,
               u.identificacion as doctor_identificacion,
               u.firma_imagen as doctor_firma,
               i.nombre as institucion
        FROM planes_nutricionales pl
        JOIN pacientes pa ON pl.paciente_id = pa.id
        JOIN usuarios u   ON pl.doctor_id   = u.id
        LEFT JOIN instituciones i ON pa.institucion_id = i.id
        WHERE pl.id = :pid
    """), {"pid": plan_id}).fetchone()

    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")

    try:
        pdf_bytes = generar_pdf_plan(
            plan_texto             = plan.contenido_plan,
            paciente_nombre        = plan.paciente_nombre,
            paciente_identificacion= plan.paciente_identificacion,
            doctor_nombre          = plan.doctor_nombre,
            doctor_email           = plan.doctor_email,
            doctor_identificacion  = plan.doctor_identificacion,
            doctor_firma_b64       = plan.doctor_firma,
            institucion            = plan.institucion,
            calorias               = plan.calorias_estimadas or 0,
            carbohidratos_g        = plan.carbohidratos_g or 0,
            proteinas_g            = plan.proteinas_g or 0,
            grasas_g               = plan.grasas_g or 0,
            version                = plan.version or 1,
            fecha_plan             = plan.created_at,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando PDF: {e}")

    nombre_archivo = f"plan_{plan.paciente_nombre.replace(' ', '_')}_v{plan.version}.pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"'}
    )


@router.get("/historial/planes")
async def historial_planes(
    identificacion: Optional[str] = Query(None, description="Cédula del paciente"),
    doctor_email: Optional[str]   = Query(None, description="Email del doctor"),
    current_user=Depends(require_role("doctor", "directivo", "admin")),
    db: Session = Depends(get_db)
):
    if current_user.rol == "doctor":
        base = "SELECT * FROM v_historial_planes WHERE doctor = :u"
        params = {"u": current_user.username}
    elif current_user.rol == "directivo":
        base = """
            SELECT vhp.* FROM v_historial_planes vhp
            JOIN usuarios u ON vhp.doctor = u.username
            WHERE u.institucion_id = :inst
        """
        params = {"inst": current_user.institucion_id}
    else:
        base = "SELECT * FROM v_historial_planes WHERE 1=1"
        params = {}

    if identificacion:
        base += " AND identificacion_paciente LIKE :ident"
        params["ident"] = f"%{identificacion}%"
    if doctor_email:
        base += " AND doctor_email LIKE :demail"
        params["demail"] = f"%{doctor_email}%"

    rows = db.execute(text(base + " ORDER BY fecha_plan DESC"), params).fetchall()
    return [dict(r._mapping) for r in rows]
