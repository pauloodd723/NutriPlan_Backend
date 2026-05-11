"""
NUTRIPLAN - Generador de PDF para planes nutricionales
Usa reportlab (pip install reportlab)
"""
import io
import base64
from datetime import datetime
from typing import Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import PageBreak

# ── Colores corporativos ──────────────────────────────────
VERDE      = HexColor("#22c55e")
VERDE_OSC  = HexColor("#16a34a")
VERDE_CLAR = HexColor("#dcfce7")
AZUL       = HexColor("#3b82f6")
AZUL_CLAR  = HexColor("#eff6ff")
GRIS_OSC   = HexColor("#1e293b")
GRIS_MED   = HexColor("#475569")
GRIS_CLAR  = HexColor("#f1f5f9")
AMBAR      = HexColor("#f59e0b")
ROJO       = HexColor("#ef4444")
ROJO_CLAR  = HexColor("#fef2f2")
BLANCO     = white


def _styles():
    base = getSampleStyleSheet()

    estilos = {
        "titulo": ParagraphStyle("titulo",
            fontName="Helvetica-Bold", fontSize=20,
            textColor=VERDE_OSC, alignment=TA_CENTER, spaceAfter=4),
        "subtitulo": ParagraphStyle("subtitulo",
            fontName="Helvetica", fontSize=10,
            textColor=GRIS_MED, alignment=TA_CENTER, spaceAfter=12),
        "seccion": ParagraphStyle("seccion",
            fontName="Helvetica-Bold", fontSize=11,
            textColor=white, spaceAfter=6, spaceBefore=14,
            leftIndent=8),
        "dia": ParagraphStyle("dia",
            fontName="Helvetica-Bold", fontSize=10,
            textColor=VERDE_OSC, spaceAfter=4, spaceBefore=8),
        "comida_titulo": ParagraphStyle("comida_titulo",
            fontName="Helvetica-Bold", fontSize=9,
            textColor=AZUL, spaceAfter=2),
        "item": ParagraphStyle("item",
            fontName="Helvetica", fontSize=8.5,
            textColor=GRIS_OSC, leftIndent=10, spaceAfter=1),
        "macro": ParagraphStyle("macro",
            fontName="Helvetica-Oblique", fontSize=8,
            textColor=GRIS_MED, leftIndent=10, spaceAfter=4),
        "total_dia": ParagraphStyle("total_dia",
            fontName="Helvetica-Bold", fontSize=8.5,
            textColor=VERDE_OSC, spaceAfter=2),
        "recomendacion": ParagraphStyle("recomendacion",
            fontName="Helvetica", fontSize=8.5,
            textColor=GRIS_OSC, leftIndent=6, spaceAfter=3),
        "aviso": ParagraphStyle("aviso",
            fontName="Helvetica-Oblique", fontSize=8,
            textColor=GRIS_MED, alignment=TA_CENTER),
        "firma_label": ParagraphStyle("firma_label",
            fontName="Helvetica", fontSize=8,
            textColor=GRIS_MED, alignment=TA_CENTER),
        "normal": base["Normal"],
    }
    return estilos


def _banner(texto: str, color_fondo=None, estilos=None) -> Table:
    """Crea una celda tipo banner de sección."""
    color_fondo = color_fondo or VERDE
    p = Paragraph(texto, estilos["seccion"])
    t = Table([[p]], colWidths=[17 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color_fondo),
        ("ROUNDEDCORNERS", [4]),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
    ]))
    return t


def generar_pdf_plan(
    plan_texto: str,
    paciente_nombre: str,
    paciente_identificacion: Optional[str],
    doctor_nombre: Optional[str],
    doctor_email: Optional[str],
    doctor_identificacion: Optional[str],
    doctor_firma_b64: Optional[str],
    institucion: Optional[str],
    calorias: int,
    carbohidratos_g: float,
    proteinas_g: float,
    grasas_g: float,
    version: int,
    fecha_plan: Optional[datetime] = None,
) -> bytes:
    """
    Genera el PDF y lo retorna como bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f"Plan Nutricional — {paciente_nombre}",
        author=doctor_nombre or "NutriPlan",
    )

    ES = _styles()
    story = []

    # ── ENCABEZADO ─────────────────────────────────────────
    fecha_str = (fecha_plan or datetime.now()).strftime("%d/%m/%Y")
    header_data = [[
        Paragraph(f"<b>🌿 NutriPlan</b>", ParagraphStyle("lh", fontName="Helvetica-Bold",
                  fontSize=16, textColor=VERDE_OSC)),
        Paragraph(f"Plan v{version} &nbsp;&nbsp; {fecha_str}", ParagraphStyle("rh",
                  fontName="Helvetica", fontSize=9, textColor=GRIS_MED, alignment=TA_RIGHT)),
    ]]
    header_t = Table(header_data, colWidths=[9 * cm, 8 * cm])
    header_t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 1.5, VERDE),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(header_t)
    story.append(Spacer(1, 10))

    # ── TÍTULO + DATOS DEL PACIENTE ────────────────────────
    inst_str  = institucion or ""
    ident_str = f"CC {paciente_identificacion}" if paciente_identificacion else ""

    # Título principal con espacio generoso
    story.append(Spacer(1, 8))
    story.append(Paragraph("PLAN NUTRICIONAL PARA PREDIABETES", ES["titulo"]))
    story.append(Spacer(1, 14))

    # Tarjeta del paciente — separada visualmente del título
    filas_paciente = []

    # Nombre del paciente — grande y prominente
    filas_paciente.append([
        Paragraph("PACIENTE", ParagraphStyle("etiq", fontName="Helvetica-Bold",
                  fontSize=7, textColor=VERDE_OSC, letterSpacing=1)),
        Paragraph(paciente_nombre, ParagraphStyle("nomPac", fontName="Helvetica-Bold",
                  fontSize=14, textColor=GRIS_OSC)),
    ])

    # Identificación si existe
    if ident_str:
        filas_paciente.append([
            Paragraph("IDENTIFICACIÓN", ParagraphStyle("etiq2", fontName="Helvetica-Bold",
                      fontSize=7, textColor=GRIS_MED, letterSpacing=1)),
            Paragraph(ident_str, ParagraphStyle("identPac", fontName="Helvetica",
                      fontSize=10, textColor=GRIS_MED)),
        ])

    # Institución si existe
    if inst_str:
        filas_paciente.append([
            Paragraph("INSTITUCIÓN", ParagraphStyle("etiq3", fontName="Helvetica-Bold",
                      fontSize=7, textColor=GRIS_MED, letterSpacing=1)),
            Paragraph(inst_str, ParagraphStyle("instPac", fontName="Helvetica",
                      fontSize=10, textColor=GRIS_MED)),
        ])

    t_paciente = Table(filas_paciente, colWidths=[3.5 * cm, 13.5 * cm])
    t_paciente.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), VERDE_CLAR),
        ("LINEAFTER",     (0, 0), (0, -1),  1, VERDE),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING",   (0, 0), (0, -1),  12),
        ("LEFTPADDING",   (1, 0), (1, -1),  14),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(t_paciente)
    story.append(Spacer(1, 14))

    # ── RESUMEN MACROS ─────────────────────────────────────
    macro_data = [
        [
            Paragraph(f"<b>{calorias}</b><br/><font size=7>kcal/día</font>",
                      ParagraphStyle("mc", fontName="Helvetica-Bold", fontSize=14,
                                     textColor=VERDE_OSC, alignment=TA_CENTER)),
            Paragraph(f"<b>{carbohidratos_g}g</b><br/><font size=7>Carbohidratos</font>",
                      ParagraphStyle("mc2", fontName="Helvetica-Bold", fontSize=12,
                                     textColor=AZUL, alignment=TA_CENTER)),
            Paragraph(f"<b>{proteinas_g}g</b><br/><font size=7>Proteínas</font>",
                      ParagraphStyle("mc3", fontName="Helvetica-Bold", fontSize=12,
                                     textColor=AMBAR, alignment=TA_CENTER)),
            Paragraph(f"<b>{grasas_g}g</b><br/><font size=7>Grasas</font>",
                      ParagraphStyle("mc4", fontName="Helvetica-Bold", fontSize=12,
                                     textColor=GRIS_MED, alignment=TA_CENTER)),
        ]
    ]
    macro_t = Table(macro_data, colWidths=[4.25 * cm] * 4)
    macro_t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (0, 0), VERDE_CLAR),
        ("BACKGROUND",    (1, 0), (1, 0), AZUL_CLAR),
        ("BACKGROUND",    (2, 0), (2, 0), HexColor("#fffbeb")),
        ("BACKGROUND",    (3, 0), (3, 0), GRIS_CLAR),
        ("ROUNDEDCORNERS", [6]),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("GRID",          (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
    ]))
    story.append(macro_t)
    story.append(Spacer(1, 14))

    # ── MODELO DEL PLATO ───────────────────────────────────
    import os
    plato_path = os.path.join(os.path.dirname(__file__), "plato_saludable.png")
    if not os.path.exists(plato_path):
        # Buscar en directorio raíz del proyecto
        plato_path = os.path.join(os.getcwd(), "plato_saludable.png")

    if os.path.exists(plato_path):
        story.append(_banner("🍽️  CÓMO ARMAR SU PLATO EN CADA COMIDA", VERDE, ES))
        story.append(Spacer(1, 6))
        # Imagen del plato centrada
        plato_img = Image(plato_path, width=7*cm, height=7*cm, hAlign="CENTER")
        story.append(plato_img)
        # Leyenda debajo de la imagen
        leyenda_data = [
            [Paragraph("🟢  Mitad del plato", ParagraphStyle("ley", fontName="Helvetica-Bold", fontSize=8.5, textColor=HexColor("#085041"))),
             Paragraph("Verduras y ensaladas de cualquier tipo y color", ParagraphStyle("ley2", fontName="Helvetica", fontSize=8.5, textColor=GRIS_OSC))],
            [Paragraph("🔵  Un cuarto del plato", ParagraphStyle("ley", fontName="Helvetica-Bold", fontSize=8.5, textColor=HexColor("#042C53"))),
             Paragraph("Carne, pollo, pescado, huevo, frijoles o lentejas", ParagraphStyle("ley2", fontName="Helvetica", fontSize=8.5, textColor=GRIS_OSC))],
            [Paragraph("🟡  Un cuarto del plato", ParagraphStyle("ley", fontName="Helvetica-Bold", fontSize=8.5, textColor=HexColor("#412402"))),
             Paragraph("Arroz, papa, yuca, plátano, arepa u otro acompañamiento", ParagraphStyle("ley2", fontName="Helvetica", fontSize=8.5, textColor=GRIS_OSC))],
            [Paragraph("💧  Bebida", ParagraphStyle("ley", fontName="Helvetica-Bold", fontSize=8.5, textColor=AZUL)),
             Paragraph("Agua, aromática o jugo de fruta natural sin azúcar", ParagraphStyle("ley2", fontName="Helvetica", fontSize=8.5, textColor=GRIS_OSC))],
        ]
        leyenda_t = Table(leyenda_data, colWidths=[4.5*cm, 12*cm])
        leyenda_t.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), GRIS_CLAR),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
            ("GRID",          (0, 0), (-1, -1), 0.3, HexColor("#e2e8f0")),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS",(0, 0), (-1, -1), [white, GRIS_CLAR]),
        ]))
        story.append(leyenda_t)
        story.append(Paragraph(
            "Modelo del plato saludable · ADA 2026 — adaptado para Colombia",
            ParagraphStyle("ref_plato", fontName="Helvetica-Oblique", fontSize=7.5,
                           textColor=GRIS_MED, alignment=TA_CENTER, spaceBefore=3)
        ))
        story.append(Spacer(1, 14))

    # ── PLAN SEMANAL ───────────────────────────────────────
    story.append(_banner("📅  PLAN SEMANAL DETALLADO", VERDE, ES))
    story.append(Spacer(1, 6))

    # Parsear el plan_texto para extraer los días
    _parse_plan_semanal(plan_texto, story, ES)

    story.append(Spacer(1, 8))

    # ── ALIMENTOS ─────────────────────────────────────────
    story.append(_banner("✅  ALIMENTOS PERMITIDOS", VERDE, ES))
    story.append(Spacer(1, 4))
    _parse_seccion(plan_texto, "ALIMENTOS PERMITIDOS", "ALIMENTOS A EVITAR", story, ES, VERDE_CLAR)

    story.append(Spacer(1, 6))
    story.append(_banner("❌  ALIMENTOS A EVITAR", ROJO, ES))
    story.append(Spacer(1, 4))
    _parse_seccion(plan_texto, "ALIMENTOS A EVITAR", "RECOMENDACIONES", story, ES, ROJO_CLAR)

    story.append(Spacer(1, 6))
    story.append(_banner("💡  RECOMENDACIONES CLÍNICAS", AZUL, ES))
    story.append(Spacer(1, 4))
    _parse_recomendaciones(plan_texto, story, ES)

    story.append(Spacer(1, 10))

    # ── AVISO MÉDICO ───────────────────────────────────────
    aviso_data = [[
        Paragraph(
            "⚕️ <b>AVISO MÉDICO:</b> Este plan es orientativo y fue generado con base en guías ADA 2024 y OMS. "
            "No reemplaza la consulta con un médico o nutricionista certificado.",
            ParagraphStyle("aviso2", fontName="Helvetica-Oblique", fontSize=8,
                           textColor=GRIS_MED, alignment=TA_CENTER)
        )
    ]]
    aviso_t = Table(aviso_data, colWidths=[17 * cm])
    aviso_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GRIS_CLAR),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("ROUNDEDCORNERS", [4]),
    ]))
    story.append(aviso_t)
    story.append(Spacer(1, 16))

    # ── SECCIÓN FIRMA DEL DOCTOR ───────────────────────────
    _agregar_firma(story, ES, doctor_nombre, doctor_email,
                   doctor_identificacion, doctor_firma_b64, fecha_str)

    doc.build(story)
    return buffer.getvalue()


def _parse_plan_semanal(texto: str, story: list, ES: dict):
    """Extrae los días del plan y los agrega al story."""
    lineas = texto.split("\n")
    dia_actual = None
    comida_actual = None
    items_comida = []
    macro_linea = None

    DIAS = ["LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES", "SÁBADO", "DOMINGO",
            "MIERCOLES", "SABADO"]
    COMIDAS = {
        "DESAYUNO": "🌅 Desayuno",
        "MERIENDA MAÑANA": "🍎 Merienda mañana",
        "ALMUERZO": "☀️ Almuerzo",
        "MERIENDA TARDE": "🫐 Merienda tarde",
        "CENA": "🌙 Cena",
    }

    def flush_comida():
        nonlocal comida_actual, items_comida, macro_linea
        if comida_actual and items_comida:
            story.append(Paragraph(comida_actual, ES["comida_titulo"]))
            for it in items_comida:
                story.append(Paragraph(f"• {it}", ES["item"]))
            if macro_linea:
                story.append(Paragraph(macro_linea, ES["macro"]))
            items_comida = []
            macro_linea = None
            comida_actual = None

    for linea in lineas:
        l = linea.strip()
        if not l:
            continue

        # Detectar día
        es_dia = any(d in l.upper() for d in DIAS) and ("📆" in l or l.upper().startswith(d) for d in DIAS)
        if "📆" in l:
            flush_comida()
            dia_txt = l.replace("📆", "").strip()
            story.append(Paragraph(f"📆 {dia_txt}", ES["dia"]))
            story.append(HRFlowable(width="100%", thickness=0.5, color=VERDE_CLAR))
            dia_actual = dia_txt
            continue

        # Detectar comida
        comida_detectada = None
        for key, label in COMIDAS.items():
            if key in l.upper():
                comida_detectada = label
                break
        if comida_detectada:
            flush_comida()
            # El nombre específico de la comida viene después de ":"
            if ":" in l:
                nombre_comida = l.split(":", 1)[1].strip()
                comida_actual = f"{comida_detectada}: {nombre_comida}"
            else:
                comida_actual = comida_detectada
            continue

        # Detectar ítem de alimento
        if l.startswith("•") or l.startswith("-"):
            texto_item = l.lstrip("•-").strip()
            if texto_item:
                items_comida.append(texto_item)
            continue

        # Detectar línea de macros (↳ o →)
        if ("↳" in l or "→" in l) and "kcal" in l:
            macro_linea = l.replace("↳", "").replace("→", "").strip()
            continue

        # Total del día
        if "TOTAL DÍA" in l.upper() or "TOTAL DEL DÍA" in l.upper():
            flush_comida()
            total_txt = l.replace("📊", "").strip()
            story.append(Paragraph(total_txt, ES["total_dia"]))
            story.append(Spacer(1, 4))
            continue

    flush_comida()


def _parse_seccion(texto: str, inicio: str, fin: str, story: list, ES: dict, bg_color):
    """Extrae líneas entre dos marcadores y las agrega."""
    lineas = texto.split("\n")
    dentro = False
    items = []

    for l in lineas:
        ls = l.strip()
        if inicio in ls:
            dentro = True
            continue
        if fin in ls and dentro:
            break
        if dentro and ls and not all(c in "=─" for c in ls if c not in " "):
            items.append(ls)

    if not items:
        return

    rows = [[Paragraph(it, ParagraphStyle("perm", fontName="Helvetica", fontSize=8.5,
                                           textColor=GRIS_OSC))] for it in items if it]
    if rows:
        t = Table(rows, colWidths=[16.5 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), bg_color),
            ("TOPPADDING",    (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [bg_color, white]),
        ]))
        story.append(t)


def _parse_recomendaciones(texto: str, story: list, ES: dict):
    lineas = texto.split("\n")
    dentro = False
    items = []
    for l in lineas:
        ls = l.strip()
        if "RECOMENDACIONES" in ls.upper() and "CLÍNICAS" in ls.upper():
            dentro = True
            continue
        if "AVISO MÉDICO" in ls.upper() and dentro:
            break
        if dentro and ls and not all(c in "=─ " for c in ls):
            # quitar numeración
            if ls[0].isdigit() and ". " in ls:
                ls = ls.split(". ", 1)[1]
            if ls:
                items.append(ls)

    for it in items:
        story.append(Paragraph(f"• {it}", ES["recomendacion"]))


def _agregar_firma(story, ES, doctor_nombre, doctor_email,
                   doctor_identificacion, firma_b64, fecha_str):
    """Agrega la sección de firma del doctor al PDF."""
    # Línea separadora
    story.append(HRFlowable(width="100%", thickness=1, color=GRIS_CLAR))
    story.append(Spacer(1, 10))

    col_izq = []
    col_der = []

    # Columna izquierda: datos del doctor
    nombre_doc = doctor_nombre or "Doctor/a"
    col_izq.append(Paragraph(
        f"<b>Plan generado y supervisado por:</b>",
        ParagraphStyle("fg1", fontName="Helvetica-Bold", fontSize=9, textColor=GRIS_OSC)
    ))
    col_izq.append(Spacer(1, 4))
    col_izq.append(Paragraph(
        f"<b>{nombre_doc}</b>",
        ParagraphStyle("fg2", fontName="Helvetica-Bold", fontSize=11, textColor=VERDE_OSC)
    ))
    if doctor_identificacion:
        col_izq.append(Paragraph(
            f"CC {doctor_identificacion}",
            ParagraphStyle("fg3", fontName="Helvetica", fontSize=9, textColor=GRIS_MED)
        ))
    if doctor_email:
        col_izq.append(Paragraph(
            f"✉ {doctor_email}",
            ParagraphStyle("fg4", fontName="Helvetica", fontSize=9, textColor=AZUL)
        ))
    col_izq.append(Spacer(1, 4))
    col_izq.append(Paragraph(
        f"Fecha: {fecha_str}",
        ParagraphStyle("fg5", fontName="Helvetica", fontSize=8, textColor=GRIS_MED)
    ))

    # Columna derecha: firma o espacio en blanco
    if firma_b64:
        try:
            # Decodificar base64
            if "," in firma_b64:
                firma_b64 = firma_b64.split(",", 1)[1]
            firma_bytes = base64.b64decode(firma_b64)
            firma_buf = io.BytesIO(firma_bytes)
            firma_img = Image(firma_buf, width=5.5 * cm, height=2.5 * cm)
            firma_img.hAlign = "CENTER"
            col_der.append(firma_img)
            col_der.append(Paragraph("Firma digital del profesional", ES["firma_label"]))
        except Exception as e:
            col_der.append(Spacer(1, 40))
            col_der.append(Paragraph("_______________________", ES["firma_label"]))
            col_der.append(Paragraph("Firma del profesional", ES["firma_label"]))
    else:
        col_der.append(Spacer(1, 40))
        col_der.append(Paragraph("_______________________", ES["firma_label"]))
        col_der.append(Paragraph("Firma del profesional", ES["firma_label"]))

    from reportlab.platypus import KeepInFrame
    t_firma = Table(
        [[col_izq, col_der]],
        colWidths=[10 * cm, 7 * cm]
    )
    t_firma.setStyle(TableStyle([
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("ALIGN",         (1, 0), (1, 0),   "CENTER"),
        ("BACKGROUND",    (0, 0), (-1, -1), GRIS_CLAR),
        ("ROUNDEDCORNERS", [6]),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING",   (0, 0), (-1, -1), 12),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
    ]))
    story.append(t_firma)
