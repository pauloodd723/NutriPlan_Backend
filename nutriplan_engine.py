"""
NUTRIPLAN - Motor de generación de planes nutricionales
Basado en guías clínicas: ADA 2024, OMS, Sociedad Colombiana de Endocrinología
- Porciones ajustadas al objetivo calórico real del paciente
- Alimentos filtrados según objetivo clínico y condiciones
- Sin dependencias externas de IA
"""

import random
from typing import List, Dict, Tuple

# ============================================================
# BANCO DE ALIMENTOS BASE (por porción estándar)
# cal, carb, prot, gras = por porción estándar indicada
# kcal_100g = para escalar porciones
# ============================================================

ALIMENTOS = {
    "carbohidratos_buenos": [
        {"nombre": "Arroz integral",              "porcion_base": "1/2 taza cocida (100g)",   "cal": 111, "carb": 23,   "prot": 2.6, "gras": 0.9, "kcal_100g": 111, "gramos_base": 100},
        {"nombre": "Avena en hojuelas",            "porcion_base": "1/2 taza (45g)",           "cal": 166, "carb": 28,   "prot": 6,   "gras": 3.5, "kcal_100g": 369, "gramos_base": 45},
        {"nombre": "Quinua cocida",                "porcion_base": "1/2 taza (92g)",           "cal": 111, "carb": 20,   "prot": 4,   "gras": 1.8, "kcal_100g": 120, "gramos_base": 92},
        {"nombre": "Lenteja cocida",               "porcion_base": "1/2 taza (100g)",          "cal": 116, "carb": 20,   "prot": 9,   "gras": 0.4, "kcal_100g": 116, "gramos_base": 100},
        {"nombre": "Frijol rojo cocido",           "porcion_base": "1/2 taza (90g)",           "cal": 112, "carb": 20,   "prot": 7.6, "gras": 0.5, "kcal_100g": 124, "gramos_base": 90},
        {"nombre": "Garbanzo cocido",              "porcion_base": "1/2 taza (82g)",           "cal": 135, "carb": 22,   "prot": 7,   "gras": 2.1, "kcal_100g": 164, "gramos_base": 82},
        {"nombre": "Papa cocida (con cáscara)",    "porcion_base": "1 unidad mediana (150g)",  "cal": 129, "carb": 29,   "prot": 3,   "gras": 0.2, "kcal_100g": 86,  "gramos_base": 150},
        {"nombre": "Yuca cocida",                  "porcion_base": "1/2 taza (100g)",          "cal": 160, "carb": 38,   "prot": 1.4, "gras": 0.3, "kcal_100g": 160, "gramos_base": 100},
        {"nombre": "Plátano verde cocido",         "porcion_base": "1 tajada mediana (80g)",   "cal": 96,  "carb": 23,   "prot": 1,   "gras": 0.2, "kcal_100g": 120, "gramos_base": 80},
        {"nombre": "Pan integral",                 "porcion_base": "1 tajada (30g)",           "cal": 69,  "carb": 12,   "prot": 3.6, "gras": 1,   "kcal_100g": 230, "gramos_base": 30},
        {"nombre": "Arepa de maíz",                "porcion_base": "1 unidad mediana (80g)",   "cal": 160, "carb": 32,   "prot": 4,   "gras": 2.5, "kcal_100g": 200, "gramos_base": 80},
        {"nombre": "Maíz tierno cocido",           "porcion_base": "1/2 taza (80g)",           "cal": 67,  "carb": 15,   "prot": 2.5, "gras": 0.9, "kcal_100g": 84,  "gramos_base": 80},
    ],
    "proteinas": [
        {"nombre": "Pechuga de pollo a la plancha","porcion_base": "120g",                     "cal": 165, "carb": 0,    "prot": 31,  "gras": 3.6, "kcal_100g": 138, "gramos_base": 120},
        {"nombre": "Filete de pescado (tilapia)",  "porcion_base": "120g",                     "cal": 130, "carb": 0,    "prot": 26,  "gras": 2.7, "kcal_100g": 108, "gramos_base": 120},
        {"nombre": "Atún en agua",                 "porcion_base": "1 lata (120g)",            "cal": 132, "carb": 0,    "prot": 29,  "gras": 1.2, "kcal_100g": 110, "gramos_base": 120},
        {"nombre": "Carne de res magra (lomo)",    "porcion_base": "100g",                     "cal": 158, "carb": 0,    "prot": 26,  "gras": 5.4, "kcal_100g": 158, "gramos_base": 100},
        {"nombre": "Huevo entero",                 "porcion_base": "2 unidades (120g)",        "cal": 156, "carb": 1.2,  "prot": 12,  "gras": 10,  "kcal_100g": 130, "gramos_base": 120},
        {"nombre": "Clara de huevo",               "porcion_base": "3 claras (99g)",           "cal": 51,  "carb": 0.7,  "prot": 10.5,"gras": 0.2, "kcal_100g": 52,  "gramos_base": 99},
        {"nombre": "Tofu firme",                   "porcion_base": "150g",                     "cal": 114, "carb": 2.8,  "prot": 12,  "gras": 7.2, "kcal_100g": 76,  "gramos_base": 150},
        {"nombre": "Queso campesino bajo en grasa","porcion_base": "60g",                      "cal": 120, "carb": 1.5,  "prot": 15,  "gras": 6,   "kcal_100g": 200, "gramos_base": 60},
        {"nombre": "Sardina en agua",              "porcion_base": "1 lata (90g)",             "cal": 117, "carb": 0,    "prot": 20,  "gras": 4.2, "kcal_100g": 130, "gramos_base": 90},
        {"nombre": "Pechuga de pavo",              "porcion_base": "120g",                     "cal": 162, "carb": 0,    "prot": 33.6,"gras": 2.4, "kcal_100g": 135, "gramos_base": 120},
    ],
    "verduras": [
        {"nombre": "Brócoli al vapor",             "porcion_base": "1 taza (91g)",             "cal": 31,  "carb": 6,    "prot": 2.6, "gras": 0.3, "kcal_100g": 34,  "gramos_base": 91},
        {"nombre": "Espinaca cocida",              "porcion_base": "1 taza (180g)",            "cal": 41,  "carb": 6.8,  "prot": 5.4, "gras": 0.5, "kcal_100g": 23,  "gramos_base": 180},
        {"nombre": "Zanahoria cocida",             "porcion_base": "1/2 taza (78g)",           "cal": 27,  "carb": 6.4,  "prot": 0.6, "gras": 0.1, "kcal_100g": 35,  "gramos_base": 78},
        {"nombre": "Pepino cohombro",              "porcion_base": "1 taza (133g)",            "cal": 16,  "carb": 3.8,  "prot": 0.7, "gras": 0.1, "kcal_100g": 12,  "gramos_base": 133},
        {"nombre": "Tomate",                       "porcion_base": "1 mediano (123g)",         "cal": 22,  "carb": 4.8,  "prot": 1.1, "gras": 0.2, "kcal_100g": 18,  "gramos_base": 123},
        {"nombre": "Cebolla cabezona",             "porcion_base": "1/2 taza (80g)",           "cal": 32,  "carb": 7.5,  "prot": 0.9, "gras": 0.1, "kcal_100g": 40,  "gramos_base": 80},
        {"nombre": "Pimentón rojo",                "porcion_base": "1/2 taza (75g)",           "cal": 19,  "carb": 4.4,  "prot": 0.7, "gras": 0.2, "kcal_100g": 25,  "gramos_base": 75},
        {"nombre": "Calabacín (zucchini)",         "porcion_base": "1 taza (124g)",            "cal": 21,  "carb": 3.9,  "prot": 1.5, "gras": 0.4, "kcal_100g": 17,  "gramos_base": 124},
        {"nombre": "Repollo cocido",               "porcion_base": "1 taza (150g)",            "cal": 34,  "carb": 7.6,  "prot": 1.9, "gras": 0.1, "kcal_100g": 23,  "gramos_base": 150},
        {"nombre": "Habichuela (vainita)",         "porcion_base": "1 taza (125g)",            "cal": 44,  "carb": 10,   "prot": 2.4, "gras": 0.4, "kcal_100g": 35,  "gramos_base": 125},
        {"nombre": "Berenjena a la plancha",       "porcion_base": "1 taza (100g)",            "cal": 25,  "carb": 5.9,  "prot": 1,   "gras": 0.2, "kcal_100g": 25,  "gramos_base": 100},
        {"nombre": "Ensalada mixta (lechuga+tomate+pepino)", "porcion_base": "2 tazas (150g)", "cal": 25,  "carb": 5,    "prot": 1.5, "gras": 0.3, "kcal_100g": 17,  "gramos_base": 150},
    ],
    "frutas": [
        {"nombre": "Manzana",                      "porcion_base": "1 mediana (150g)",         "cal": 78,  "carb": 21,   "prot": 0.4, "gras": 0.2},
        {"nombre": "Pera",                         "porcion_base": "1 mediana (150g)",         "cal": 85,  "carb": 23,   "prot": 0.5, "gras": 0.2},
        {"nombre": "Durazno / melocotón",          "porcion_base": "1 mediano (150g)",         "cal": 58,  "carb": 14,   "prot": 1.4, "gras": 0.4},
        {"nombre": "Fresas",                       "porcion_base": "1 taza (150g)",            "cal": 48,  "carb": 11.5, "prot": 1,   "gras": 0.5},
        {"nombre": "Papaya en cubos",              "porcion_base": "1 taza (145g)",            "cal": 62,  "carb": 16,   "prot": 0.7, "gras": 0.4},
        {"nombre": "Guayaba",                      "porcion_base": "1 mediana (90g)",          "cal": 61,  "carb": 14,   "prot": 2.6, "gras": 0.9},
        {"nombre": "Naranja",                      "porcion_base": "1 mediana (130g)",         "cal": 62,  "carb": 15,   "prot": 1.2, "gras": 0.2},
        {"nombre": "Mandarina",                    "porcion_base": "1 mediana (88g)",          "cal": 47,  "carb": 12,   "prot": 0.7, "gras": 0.3},
        {"nombre": "Mora",                         "porcion_base": "1 taza (140g)",            "cal": 61,  "carb": 13.8, "prot": 2,   "gras": 0.7},
        {"nombre": "Maracuyá (pulpa)",             "porcion_base": "3 cucharadas (45g)",       "cal": 42,  "carb": 10,   "prot": 1,   "gras": 0.3},
    ],
    "grasas_buenas": [
        {"nombre": "Aguacate",                     "porcion_base": "1/4 unidad (50g)",         "cal": 80,  "carb": 4.3,  "prot": 1,   "gras": 7.3},
        {"nombre": "Almendras",                    "porcion_base": "20 unidades (28g)",        "cal": 163, "carb": 6.1,  "prot": 6,   "gras": 14},
        {"nombre": "Nueces",                       "porcion_base": "7 mitades (28g)",          "cal": 185, "carb": 3.9,  "prot": 4.3, "gras": 18.5},
        {"nombre": "Aceite de oliva extra virgen", "porcion_base": "1 cucharada (14ml)",       "cal": 119, "carb": 0,    "prot": 0,   "gras": 13.5},
        {"nombre": "Semillas de chía",             "porcion_base": "2 cucharadas (20g)",       "cal": 97,  "carb": 8.3,  "prot": 3.3, "gras": 6.1},
        {"nombre": "Maní sin sal",                 "porcion_base": "2 cucharadas (32g)",       "cal": 188, "carb": 6.1,  "prot": 8.5, "gras": 16},
    ],
    "lacteos": [
        {"nombre": "Leche descremada",             "porcion_base": "1 vaso (240ml)",           "cal": 83,  "carb": 12,   "prot": 8.2, "gras": 0.2},
        {"nombre": "Yogur natural sin azúcar",     "porcion_base": "1 pote (170g)",            "cal": 100, "carb": 11,   "prot": 9,   "gras": 2.5},
        {"nombre": "Yogur griego sin azúcar",      "porcion_base": "3/4 taza (170g)",          "cal": 100, "carb": 6,    "prot": 17,  "gras": 0.7},
        {"nombre": "Kumis bajo en grasa",          "porcion_base": "1 vaso (200ml)",           "cal": 90,  "carb": 10,   "prot": 7,   "gras": 2},
    ],
    "bebidas": [
        {"nombre": "Agua con limón",               "porcion_base": "1 vaso (250ml)",           "cal": 5,   "carb": 1.2,  "prot": 0.1, "gras": 0},
        {"nombre": "Agua aromática sin azúcar",    "porcion_base": "1 taza (240ml)",           "cal": 2,   "carb": 0.5,  "prot": 0,   "gras": 0},
        {"nombre": "Té verde sin azúcar",          "porcion_base": "1 taza (240ml)",           "cal": 2,   "carb": 0,    "prot": 0,   "gras": 0},
        {"nombre": "Café negro sin azúcar",        "porcion_base": "1 taza (240ml)",           "cal": 5,   "carb": 0,    "prot": 0.3, "gras": 0},
    ],
}

# ============================================================
# DISTRIBUCIÓN CALÓRICA POR COMIDA según número de comidas
# ============================================================

DISTRIBUCION_CALORICA = {
    3: {"desayuno": 0.30, "almuerzo": 0.40, "cena": 0.30},
    4: {"desayuno": 0.25, "merienda_am": 0.12, "almuerzo": 0.38, "cena": 0.25},
    5: {"desayuno": 0.22, "merienda_am": 0.10, "almuerzo": 0.35, "merienda_pm": 0.10, "cena": 0.23},
    6: {"desayuno": 0.20, "merienda_am": 0.10, "almuerzo": 0.30, "merienda_pm": 0.10, "cena": 0.20, "merienda_noche": 0.10},
}

# ============================================================
# CÁLCULO CALÓRICO — Harris-Benedict + ajuste por objetivo
# ============================================================

def calcular_calorias(sexo: str, peso: float, estatura: float, edad: int,
                      actividad: str, objetivo: str, imc: float) -> int:
    # TMB
    if sexo == "Femenino":
        tmb = 447.593 + (9.247 * peso) + (3.098 * estatura) - (4.330 * edad)
    else:
        tmb = 88.362 + (13.397 * peso) + (4.799 * estatura) - (5.677 * edad)

    factores = {
        "sedentario": 1.2,
        "ligero":     1.375,
        "moderado":   1.55,
        "activo":     1.725,
        "muy_activo": 1.9,
    }
    tdee = tmb * factores.get(actividad, 1.2)

    # Ajuste por objetivo clínico
    # ADA 2024: déficit de 500-750 kcal/día para pérdida de peso en prediabetes con sobrepeso
    if objetivo == "perder_peso":
        if imc >= 30:
            return max(1200 if sexo == "Femenino" else 1500, int(tdee - 600))
        else:
            return max(1200 if sexo == "Femenino" else 1500, int(tdee - 300))
    elif objetivo == "reducir_glucosa":
        # Déficit leve + reducción de carbs → baja carga glucémica
        return int(tdee * 0.88)
    elif objetivo == "prevenir_diabetes":
        # DPP (Diabetes Prevention Program): reducir 5-7% peso si IMC>=25
        if imc >= 25:
            return max(1200 if sexo == "Femenino" else 1500, int(tdee - 500))
        return int(tdee * 0.95)
    else:  # mantener_peso
        return int(tdee)


def calcular_macros(calorias: int, objetivo: str, condiciones: List[str],
                    hba1c: float = None, imc: float = None) -> Dict:
    """
    Distribución de macros según objetivo + condiciones.
    Basado en ADA 2024 Standards of Care in Diabetes.
    """

    # Defaults ADA para prediabetes
    pct_carb = 0.40   # 40% — bajo para control glucémico
    pct_prot = 0.25   # 25%
    pct_gras = 0.35   # 35%

    # Ajuste por objetivo principal
    if objetivo == "reducir_glucosa":
        pct_carb = 0.35   # más bajo para reducir picos
        pct_prot = 0.28
        pct_gras = 0.37
    elif objetivo == "perder_peso":
        pct_carb = 0.38
        pct_prot = 0.30   # más proteína → saciedad
        pct_gras = 0.32
    elif objetivo == "prevenir_diabetes":
        pct_carb = 0.40
        pct_prot = 0.25
        pct_gras = 0.35

    # Ajuste por condiciones (sobrescriben si aplica)
    if "Enfermedad renal" in condiciones:
        pct_prot = 0.12   # <0.8g/kg según KDIGO
        pct_carb = 0.48
        pct_gras = 0.40
    if "Colesterol alto" in condiciones:
        pct_gras = 0.27   # reducir grasa saturada
        pct_carb = 0.45
        pct_prot = max(pct_prot, 0.28)
    if "Hígado graso" in condiciones:
        pct_carb = 0.35   # reducir carbs totales
        pct_prot = 0.30
        pct_gras = 0.35
    if "Triglicéridos altos" in condiciones:
        pct_carb = 0.32   # restricción fuerte de carbs
        pct_prot = 0.30
        pct_gras = 0.38
    if "Hipertensión" in condiciones:
        pct_gras = min(pct_gras, 0.30)   # reducir grasas totales

    # Normalizar a 100%
    total_pct = pct_carb + pct_prot + pct_gras
    pct_carb /= total_pct
    pct_prot /= total_pct
    pct_gras /= total_pct

    carb_g = int((calorias * pct_carb) / 4)
    prot_g = int((calorias * pct_prot) / 4)
    gras_g = int((calorias * pct_gras) / 9)
    fibra_g = 30 if calorias >= 1800 else 25   # ADA: 25-35g/día

    return {
        "calorias":        calorias,
        "carbohidratos_g": carb_g,
        "proteinas_g":     prot_g,
        "grasas_g":        gras_g,
        "fibra_g":         fibra_g,
        "pct_carb":        round(pct_carb * 100),
        "pct_prot":        round(pct_prot * 100),
        "pct_gras":        round(pct_gras * 100),
    }


# ============================================================
# ESCALAR ALIMENTO según calorías objetivo de la comida
# ============================================================

def _escalar_item(alimento: Dict, cal_objetivo: float, peso_relativo: float = 1.0) -> Dict:
    """
    Devuelve el alimento con porción ajustada a cal_objetivo * peso_relativo.
    Para alimentos de bebidas/verduras que son libres, devuelve tal cual.
    """
    cal_base = alimento["cal"]
    if cal_base <= 5:   # bebidas sin calorías → sin escalar
        return {**alimento, "porcion": alimento["porcion_base"] if "porcion_base" in alimento else alimento.get("porcion", "")}

    factor = (cal_objetivo * peso_relativo) / cal_base
    factor = max(0.5, min(factor, 3.0))  # límite: entre 0.5x y 3x la porción base

    cal_real  = round(alimento["cal"]  * factor)
    carb_real = round(alimento["carb"] * factor, 1)
    prot_real = round(alimento["prot"] * factor, 1)
    gras_real = round(alimento["gras"] * factor, 1)

    # Calcular gramos escalados si tiene gramos_base
    if "gramos_base" in alimento:
        gramos = round(alimento["gramos_base"] * factor)
        porcion = f"{gramos}g"
    else:
        porcion = alimento.get("porcion_base", alimento.get("porcion", ""))

    return {
        "nombre": alimento["nombre"],
        "porcion": porcion,
        "cal":  cal_real,
        "carb": carb_real,
        "prot": prot_real,
        "gras": gras_real,
    }


def _totales(items: List[Dict]) -> Dict:
    return {
        "calorias":       round(sum(a["cal"]  for a in items)),
        "carbohidratos_g": round(sum(a["carb"] for a in items), 1),
        "proteinas_g":    round(sum(a["prot"] for a in items), 1),
        "grasas_g":       round(sum(a["gras"] for a in items), 1),
    }


# ============================================================
# PLANTILLAS DE COMIDAS
# Cada plantilla define los roles de los items y sus pesos
# calóricos relativos (proteína ~40%, carb ~35%, grasa ~15%, veg ~10%)
# ============================================================

def _build_comida(nombre: str, items_raw: List[Dict], cal_objetivo: int,
                  pesos: List[float]) -> Dict:
    """Construye una comida escalando cada ítem según su peso calórico."""
    items = []
    for alimento, peso in zip(items_raw, pesos):
        items.append(_escalar_item(alimento, cal_objetivo, peso))

    return {
        "nombre":    nombre,
        "alimentos": [{"nombre": a["nombre"], "porcion": a["porcion"]} for a in items],
        "totales":   _totales(items),
    }


# ---- DESAYUNOS ------------------------------------------------

def generar_desayuno(cal_objetivo: int, condiciones: List[str],
                     tipo_alimentacion: str, objetivo: str) -> Dict:
    A = ALIMENTOS
    es_renal = "Enfermedad renal" in condiciones
    es_veg   = tipo_alimentacion in ["Vegetariana", "Vegana"]

    # Para reducir glucosa → priorizar proteína + grasa, menos carb simple
    if objetivo in ["reducir_glucosa"] or "Triglicéridos altos" in condiciones:
        opciones = [
            ("Huevos revueltos con brócoli y aguacate",
             [A["proteinas"][4], A["verduras"][0], A["grasas_buenas"][0], A["bebidas"][3]],
             [0.38, 0.08, 0.20, 0]),
            ("Yogur griego con fresas y semillas de chía",
             [A["lacteos"][2], A["frutas"][3], A["grasas_buenas"][4], A["bebidas"][1]],
             [0.40, 0.15, 0.20, 0]),
            ("Avena con chía y fruta baja en azúcar",
             [A["carbohidratos_buenos"][1], A["grasas_buenas"][4], A["frutas"][3], A["bebidas"][1]],
             [0.45, 0.20, 0.15, 0]),
        ]
    elif objetivo == "perder_peso":
        opciones = [
            ("Clara de huevo con espinaca y pan integral",
             [A["proteinas"][5], A["verduras"][1], A["carbohidratos_buenos"][9], A["bebidas"][3]],
             [0.42, 0.08, 0.25, 0]),
            ("Yogur griego con mora y almendras",
             [A["lacteos"][2], A["frutas"][8], A["grasas_buenas"][1], A["bebidas"][1]],
             [0.40, 0.15, 0.20, 0]),
            ("Avena con leche descremada y fresas",
             [A["carbohidratos_buenos"][1], A["lacteos"][0], A["frutas"][3], A["bebidas"][1]],
             [0.40, 0.25, 0.12, 0]),
        ]
    else:  # prevenir_diabetes / mantener_peso
        opciones = [
            ("Arepa con huevo y kumis",
             [A["carbohidratos_buenos"][10], A["proteinas"][4], A["lacteos"][3], A["bebidas"][0]],
             [0.30, 0.30, 0.20, 0]),
            ("Avena con fruta y nueces",
             [A["carbohidratos_buenos"][1], random.choice(A["frutas"][:6]), A["grasas_buenas"][2], A["bebidas"][0]],
             [0.40, 0.15, 0.20, 0]),
            ("Quinua con leche descremada y fruta",
             [A["carbohidratos_buenos"][2], A["lacteos"][0], random.choice(A["frutas"][4:]), A["bebidas"][1]],
             [0.35, 0.25, 0.15, 0]),
            ("Huevo cocido con pan integral y fruta",
             [A["proteinas"][4], A["carbohidratos_buenos"][9], random.choice(A["frutas"]), A["bebidas"][3]],
             [0.35, 0.25, 0.12, 0]),
            ("Arepa con queso campesino y kumis",
             [A["carbohidratos_buenos"][10], A["proteinas"][7], A["lacteos"][3], A["bebidas"][0]],
             [0.30, 0.25, 0.20, 0]),
        ]

    # Filtrar carnes para vegetarianos/veganos
    if es_veg:
        opciones = [(n, items, pesos) for n, items, pesos in opciones
                    if not any(a["nombre"] in ["Sardina en agua", "Pechuga de pollo a la plancha",
                                               "Pechuga de pavo"] for a in items)]
    if es_renal:
        # Evitar alta proteína animal
        opciones = [(n, items, pesos) for n, items, pesos in opciones
                    if not any(a["nombre"] in ["Queso campesino bajo en grasa",
                                               "Kumis bajo en grasa"] for a in items)]

    if not opciones:
        opciones = [("Avena con fruta y chía",
                     [A["carbohidratos_buenos"][1], A["frutas"][3], A["grasas_buenas"][4], A["bebidas"][1]],
                     [0.45, 0.15, 0.20, 0])]

    nombre, items_raw, pesos = random.choice(opciones)
    return _build_comida(nombre, items_raw, cal_objetivo, pesos)


# ---- ALMUERZOS ------------------------------------------------

def generar_almuerzo(cal_objetivo: int, condiciones: List[str],
                     tipo_alimentacion: str, objetivo: str) -> Dict:
    A = ALIMENTOS
    es_renal = "Enfermedad renal" in condiciones
    es_veg   = tipo_alimentacion in ["Vegetariana", "Vegana"]

    # Comunes a todos los objetivos (se filtran abajo)
    opciones = [
        ("Pollo a la plancha con arroz integral y ensalada",
         [A["proteinas"][0], A["carbohidratos_buenos"][0], A["verduras"][11], A["verduras"][2], A["grasas_buenas"][0], A["bebidas"][0]],
         [0.35, 0.25, 0.05, 0.05, 0.08, 0]),
        ("Filete de pescado con lenteja y brócoli",
         [A["proteinas"][1], A["carbohidratos_buenos"][3], A["verduras"][0], A["bebidas"][0]],
         [0.38, 0.28, 0.08, 0]),
        ("Sopa de frijoles con carne magra y verduras",
         [A["carbohidratos_buenos"][4], A["proteinas"][3], A["verduras"][4], A["verduras"][5], A["bebidas"][0]],
         [0.25, 0.32, 0.05, 0.05, 0]),
        ("Pechuga de pavo con quinua y vegetales salteados",
         [A["proteinas"][9], A["carbohidratos_buenos"][2], A["verduras"][6], A["verduras"][7], A["grasas_buenas"][3], A["bebidas"][0]],
         [0.36, 0.28, 0.05, 0.05, 0.06, 0]),
        ("Sancocho de pollo con plátano verde y ensalada",
         [A["proteinas"][0], A["carbohidratos_buenos"][8], A["verduras"][4], A["verduras"][5], A["verduras"][11], A["bebidas"][0]],
         [0.34, 0.22, 0.04, 0.04, 0.04, 0]),
        ("Atún con papa cocida y ensalada verde",
         [A["proteinas"][2], A["carbohidratos_buenos"][6], A["verduras"][11], A["grasas_buenas"][0], A["bebidas"][0]],
         [0.35, 0.25, 0.06, 0.08, 0]),
    ]

    opciones_veg = [
        ("Garbanzo guisado con arroz integral y vegetales",
         [A["carbohidratos_buenos"][5], A["carbohidratos_buenos"][0], A["verduras"][0], A["verduras"][2], A["grasas_buenas"][3], A["bebidas"][0]],
         [0.28, 0.25, 0.06, 0.05, 0.06, 0]),
        ("Tofu salteado con quinua y vegetales",
         [A["proteinas"][6], A["carbohidratos_buenos"][2], A["verduras"][6], A["verduras"][7], A["grasas_buenas"][3], A["bebidas"][0]],
         [0.32, 0.28, 0.05, 0.05, 0.06, 0]),
        ("Lenteja guisada con arroz integral y ensalada",
         [A["carbohidratos_buenos"][3], A["carbohidratos_buenos"][0], A["verduras"][11], A["verduras"][9], A["bebidas"][0]],
         [0.30, 0.25, 0.06, 0.06, 0]),
    ]

    pool = opciones_veg if es_veg else opciones

    # Enfermedad renal: evitar alta proteína, papa y plátano (potasio alto)
    if es_renal:
        pool = [(n, items, pesos) for n, items, pesos in pool
                if not any(a["nombre"] in ["Papa cocida (con cáscara)", "Plátano verde cocido",
                                           "Carne de res magra (lomo)"] for a in items)]

    # Colesterol alto: evitar carne roja
    if "Colesterol alto" in condiciones:
        pool = [(n, items, pesos) for n, items, pesos in pool
                if not any(a["nombre"] == "Carne de res magra (lomo)" for a in items)]

    if not pool:
        pool = opciones_veg[:1] if es_veg else opciones[:1]

    nombre, items_raw, pesos = random.choice(pool)
    return _build_comida(nombre, items_raw, cal_objetivo, pesos)


# ---- CENAS ----------------------------------------------------

def generar_cena(cal_objetivo: int, condiciones: List[str],
                 tipo_alimentacion: str, objetivo: str) -> Dict:
    """
    Cena: más liviana que almuerzo, menos carbohidratos, más proteína y verdura.
    ADA: reducir carga glucémica nocturna.
    """
    A = ALIMENTOS
    es_veg   = tipo_alimentacion in ["Vegetariana", "Vegana"]
    es_renal = "Enfermedad renal" in condiciones

    opciones = [
        ("Pescado a la plancha con ensalada y verduras",
         [A["proteinas"][1], A["verduras"][11], A["verduras"][0], A["grasas_buenas"][0], A["bebidas"][1]],
         [0.42, 0.06, 0.06, 0.08, 0]),
        ("Atún con ensalada y pan integral",
         [A["proteinas"][2], A["verduras"][11], A["grasas_buenas"][0], A["carbohidratos_buenos"][9], A["bebidas"][0]],
         [0.38, 0.06, 0.08, 0.20, 0]),
        ("Sopa de vegetales con pollo desmenuzado",
         [A["proteinas"][0], A["verduras"][8], A["verduras"][2], A["verduras"][9], A["bebidas"][0]],
         [0.40, 0.06, 0.05, 0.05, 0]),
        ("Sardinas con ensalada verde y papa cocida",
         [A["proteinas"][8], A["verduras"][11], A["carbohidratos_buenos"][6], A["bebidas"][1]],
         [0.38, 0.06, 0.20, 0]),
        ("Huevos revueltos con espinaca y tomate",
         [A["proteinas"][4], A["verduras"][1], A["verduras"][4], A["carbohidratos_buenos"][9], A["bebidas"][1]],
         [0.38, 0.06, 0.05, 0.20, 0]),
        ("Crema de brócoli y espinaca con pan integral",
         [A["verduras"][0], A["verduras"][1], A["carbohidratos_buenos"][9], A["lacteos"][0], A["bebidas"][1]],
         [0.08, 0.08, 0.25, 0.25, 0]),
    ]

    opciones_veg = [
        ("Tofu salteado con vegetales y arroz integral",
         [A["proteinas"][6], A["verduras"][6], A["verduras"][7], A["carbohidratos_buenos"][0], A["bebidas"][1]],
         [0.35, 0.05, 0.05, 0.25, 0]),
        ("Lenteja con vegetales y plátano verde",
         [A["carbohidratos_buenos"][3], A["verduras"][3], A["verduras"][4], A["carbohidratos_buenos"][8], A["bebidas"][1]],
         [0.32, 0.05, 0.05, 0.20, 0]),
        ("Crema de verduras con tostadas integrales",
         [A["verduras"][0], A["verduras"][1], A["carbohidratos_buenos"][9], A["bebidas"][1]],
         [0.10, 0.10, 0.30, 0]),
        ("Garbanzo guisado con ensalada y aguacate",
         [A["carbohidratos_buenos"][5], A["verduras"][11], A["grasas_buenas"][0], A["bebidas"][1]],
         [0.40, 0.06, 0.10, 0]),
    ]

    pool = opciones_veg if es_veg else opciones

    if es_renal:
        pool = [(n, items, pesos) for n, items, pesos in pool
                if not any(a["nombre"] in ["Sardina en agua", "Plátano verde cocido",
                                           "Papa cocida (con cáscara)"] for a in items)]

    if not pool:
        pool = [("Ensalada con huevo y aguacate",
                 [A["proteinas"][4], A["verduras"][11], A["grasas_buenas"][0], A["bebidas"][1]],
                 [0.38, 0.06, 0.10, 0])]

    nombre, items_raw, pesos = random.choice(pool)
    return _build_comida(nombre, items_raw, cal_objetivo, pesos)


# ---- MERIENDAS ------------------------------------------------

def generar_merienda(cal_objetivo: int, condiciones: List[str],
                     objetivo: str, turno: str = "am") -> Dict:
    A = ALIMENTOS
    es_renal = "Enfermedad renal" in condiciones

    opciones = [
        ("Fruta fresca con almendras",
         [random.choice(A["frutas"][:6]), A["grasas_buenas"][1]],
         [0.40, 0.45]),
        ("Yogur griego con semillas de chía",
         [A["lacteos"][2], A["grasas_buenas"][4]],
         [0.55, 0.35]),
        ("Maní sin sal con fruta",
         [A["grasas_buenas"][5], random.choice(A["frutas"])],
         [0.45, 0.40]),
        ("Nueces y mandarina",
         [A["grasas_buenas"][2], A["frutas"][7]],
         [0.50, 0.35]),
        ("Pepino con limón y fruta",
         [A["verduras"][3], random.choice(A["frutas"][4:])],
         [0.10, 0.70]),
    ]

    if es_renal:
        opciones = [(n, items, pesos) for n, items, pesos in opciones
                    if not any(a["nombre"] in ["Yogur griego sin azúcar", "Kumis bajo en grasa"] for a in items)]

    nombre, items_raw, pesos = random.choice(opciones)
    return _build_comida(nombre, items_raw, cal_objetivo, pesos)


# ============================================================
# GENERADOR PRINCIPAL DEL PLAN
# ============================================================

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def generar_plan_completo(
    nombre: str, edad: int, sexo: str, peso: float, estatura: float,
    nivel_actividad: str, objetivo: str, comidas_por_dia: int,
    glucosa_ayunas: float, hba1c: float, condiciones: List[str],
    tipo_alimentacion: str, restricciones: List[str],
    presupuesto: str, medicamentos: str = None,
    notas: str = None, alimentos_favoritos: str = None,
) -> Dict:

    condiciones = condiciones or []
    imc = round(peso / ((estatura / 100) ** 2), 1)

    # Clasificar riesgo clínico
    riesgo = "moderado"
    if (hba1c and hba1c >= 6.0) or (glucosa_ayunas and glucosa_ayunas >= 115) or imc >= 30:
        riesgo = "alto"
    elif (hba1c and hba1c >= 5.7) or (glucosa_ayunas and glucosa_ayunas >= 100) or imc >= 25:
        riesgo = "moderado"
    else:
        riesgo = "bajo"

    # Calcular requerimientos
    calorias = calcular_calorias(sexo, peso, estatura, edad, nivel_actividad, objetivo, imc)
    macros   = calcular_macros(calorias, objetivo, condiciones, hba1c, imc)

    # Distribución por comidas
    n_comidas = max(3, min(6, comidas_por_dia))
    dist = DISTRIBUCION_CALORICA.get(n_comidas, DISTRIBUCION_CALORICA[5])

    # Generar plan semanal (seed diferente por día para variedad)
    plan_dias = []
    tipo_alim = tipo_alimentacion or "Omnívora"

    for i, dia in enumerate(DIAS):
        random.seed(i * 11 + 3)

        cal_desayuno    = int(calorias * dist.get("desayuno", 0))
        cal_merienda_am = int(calorias * dist.get("merienda_am", 0))
        cal_almuerzo    = int(calorias * dist.get("almuerzo", 0))
        cal_merienda_pm = int(calorias * dist.get("merienda_pm", 0))
        cal_cena        = int(calorias * dist.get("cena", 0))

        comidas_dia = {"dia": dia}
        comidas_dia["desayuno"] = generar_desayuno(cal_desayuno, condiciones, tipo_alim, objetivo)

        if n_comidas >= 4:
            random.seed(i * 13 + 5)
            comidas_dia["merienda_am"] = generar_merienda(cal_merienda_am, condiciones, objetivo, "am")

        random.seed(i * 17 + 7)
        comidas_dia["almuerzo"] = generar_almuerzo(cal_almuerzo, condiciones, tipo_alim, objetivo)

        if n_comidas >= 5:
            random.seed(i * 19 + 9)
            comidas_dia["merienda_pm"] = generar_merienda(cal_merienda_pm, condiciones, objetivo, "pm")

        random.seed(i * 23 + 11)
        comidas_dia["cena"] = generar_cena(cal_cena, condiciones, tipo_alim, objetivo)

        # Total del día
        total = {"calorias": 0, "carbohidratos_g": 0, "proteinas_g": 0, "grasas_g": 0}
        for key in ["desayuno", "merienda_am", "almuerzo", "merienda_pm", "cena"]:
            if key in comidas_dia:
                for k in total:
                    total[k] += comidas_dia[key]["totales"][k]
        comidas_dia["total_dia"] = {k: round(v, 1) for k, v in total.items()}
        plan_dias.append(comidas_dia)

    recomendaciones = generar_recomendaciones(
        glucosa_ayunas, hba1c, imc, condiciones, objetivo, medicamentos, riesgo, peso, sexo
    )
    permitidos, evitar = generar_listas_alimentos(condiciones, restricciones, riesgo, objetivo)

    return {
        "paciente": nombre,
        "resumen_clinico": {
            "imc":              imc,
            "clasificacion_imc": clasificar_imc(imc),
            "nivel_riesgo":     riesgo,
            "calorias_diarias": calorias,
            "distribucion_macros": {
                "carbohidratos_g": macros["carbohidratos_g"],
                "proteinas_g":     macros["proteinas_g"],
                "grasas_g":        macros["grasas_g"],
                "fibra_g":         macros["fibra_g"],
                "pct_carb":        macros["pct_carb"],
                "pct_prot":        macros["pct_prot"],
                "pct_gras":        macros["pct_gras"],
            }
        },
        "plan_semanal":             plan_dias,
        "recomendaciones_clinicas": recomendaciones,
        "alimentos_permitidos":     permitidos,
        "alimentos_evitar":         evitar,
    }


def clasificar_imc(imc: float) -> str:
    if imc < 18.5: return "Bajo peso"
    if imc < 25:   return "Peso normal"
    if imc < 30:   return "Sobrepeso"
    if imc < 35:   return "Obesidad grado I"
    return "Obesidad grado II o superior"


# ============================================================
# RECOMENDACIONES CLÍNICAS PERSONALIZADAS
# ============================================================

def generar_recomendaciones(glucosa, hba1c, imc, condiciones, objetivo,
                             medicamentos, riesgo, peso, sexo) -> List[str]:
    rec = []

    # ── Por objetivo ──────────────────────────────────────────
    if objetivo == "reducir_glucosa":
        rec.append("🩸 Objetivo: reducir glucosa. Priorice proteínas y grasas saludables en cada comida antes de los carbohidratos — esto reduce el pico glucémico postprandial hasta un 30%.")
        rec.append("⏱️ Coma los carbohidratos AL FINAL de cada comida (después de verduras y proteína). Estudios ADA 2023 muestran reducción significativa del pico glucémico con esta estrategia.")
    elif objetivo == "perder_peso":
        meta_kg = round(peso * 0.05, 1)
        rec.append(f"⚖️ Objetivo: perder peso. Meta inicial recomendada: {meta_kg} kg (5% del peso actual). El DPP demostró que perder 5-7% reduce el riesgo de diabetes tipo 2 en un 58%.")
        rec.append("🍽️ Para controlar el apetito: comenzar las comidas con ensalada o sopa de verduras, luego proteína, y al final el carbohidrato. Masticar despacio (mínimo 20 masticadas por bocado).")
    elif objetivo == "prevenir_diabetes":
        rec.append("🛡️ Objetivo: prevenir diabetes tipo 2. Siguiendo este plan y 150 min/semana de ejercicio moderado, el riesgo de desarrollar diabetes se reduce entre 58-71% (Programa Nacional de Prevención de Diabetes).")
    elif objetivo == "mantener_peso":
        rec.append("⚖️ Objetivo: mantener peso. Pésese 1 vez por semana en las mismas condiciones (mañana, en ayunas). Un incremento mayor a 2 kg indica ajuste necesario en porciones.")

    # ── Base para prediabetes ──────────────────────────────────
    rec.append("🥗 Distribuir los carbohidratos uniformemente en todas las comidas del día. Evitar saltarse comidas, especialmente el desayuno.")
    rec.append("💧 Tomar mínimo 2 litros de agua al día. Sustituir bebidas azucaradas por agua, aromáticas o té sin azúcar.")
    rec.append("🚶 Realizar 150 minutos/semana de actividad física moderada. Una caminata de 10 minutos después de cada comida principal reduce la glucosa postprandial.")
    rec.append("🧂 Limitar el sodio a menos de 2,300 mg/día (1 cucharadita de sal). Condimentar con hierbas, ajo y limón.")

    # ── Por valores clínicos ───────────────────────────────────
    if glucosa and glucosa >= 110:
        rec.append(f"🩸 Su glucosa en ayunas ({glucosa} mg/dL) está en rango alto de prediabetes. Evite totalmente: azúcar, jugos, harinas refinadas y alimentos ultraprocesados.")
    if hba1c and hba1c >= 6.0:
        rec.append(f"⚠️ HbA1c {hba1c}% — riesgo alto. Este valor indica que el azúcar promedio de los últimos 3 meses ha estado elevado. Adherirse estrictamente al plan es urgente.")
    if imc >= 27:
        meta = round(peso * 0.05, 1)
        rec.append(f"⚖️ Reducir {meta} kg (5% del peso) tiene impacto clínico significativo en la normalización de la glucosa, independientemente del IMC final.")

    # ── Por condiciones asociadas ──────────────────────────────
    if "Hipertensión" in condiciones:
        rec.append("❤️ Hipertensión: seguir dieta DASH — aumentar frutas, verduras y lácteos descremados. Limitar sodio estrictamente. El potasio (frijoles, papa con cáscara) ayuda a bajar la presión.")
    if "Colesterol alto" in condiciones:
        rec.append("🫀 Colesterol alto: aumentar fibra soluble (avena, legumbres). Consumir aguacate, aceite de oliva y nueces diariamente. Evitar carnes grasas, mantequilla y fritos.")
    if "Triglicéridos altos" in condiciones:
        rec.append("🔬 Triglicéridos altos: los carbohidratos refinados y el alcohol los elevan más que las grasas. Elimínelos. El omega-3 del pescado 3 veces/semana los reduce.")
    if "Hígado graso" in condiciones:
        rec.append("🫁 Hígado graso: evitar completamente el alcohol y la fructosa (jugos, refrescos, miel). La pérdida del 7-10% del peso revierte el hígado graso.")
    if "SOP" in condiciones:
        rec.append("🌸 SOP: la resistencia a la insulina es central en el SOP. Dieta baja en IG y ejercicio de fuerza mejoran sensibilidad a la insulina y regulan ciclos menstruales.")
    if "Gota / ácido úrico" in condiciones:
        rec.append("🦶 Gota: evitar vísceras, mariscos y carnes rojas en exceso. Hidratarse abundantemente (3L/día). Las cerezas y la vitamina C reducen el ácido úrico.")
    if "Enfermedad renal" in condiciones:
        rec.append("🫘 Enfermedad renal: CONSULTAR CON NEFRÓLOGO antes de seguir este plan. Este plan es orientativo. Restricción de potasio, fósforo y proteínas según estadio renal.")
    if "Obesidad" in condiciones:
        rec.append("🏃 Obesidad + prediabetes: la combinación requiere déficit calórico moderado (no extremo) con alta proteína para preservar masa muscular. Evitar ayunos prolongados.")

    # ── Medicamentos ───────────────────────────────────────────
    if medicamentos:
        if "metformina" in medicamentos.lower():
            rec.append("💊 Metformina: tomar siempre con las comidas principales para reducir náuseas. No saltarse comidas. Repone vitamina B12 — considerar suplemento.")
        if "glibenclamida" in medicamentos.lower() or "glipizida" in medicamentos.lower():
            rec.append("💊 Sulfonilurea: riesgo de hipoglucemia si se salta comidas. Nunca ayune sin consultar al médico. Llevar siempre 2-3 sobres de azúcar para emergencias.")

    # ── General ────────────────────────────────────────────────
    rec.append("📅 Control médico: glucosa capilar en ayunas 2 veces/semana. HbA1c cada 3 meses. Consulta con médico o nutricionista al mes de inicio del plan.")

    return rec


# ============================================================
# LISTAS DE ALIMENTOS PERMITIDOS / EVITAR
# ============================================================

def generar_listas_alimentos(condiciones, restricciones, riesgo, objetivo) -> Tuple:
    permitidos = [
        "✅ Verduras no feculentas ilimitadas: brócoli, espinaca, pepino, tomate, pimentón, zucchini, habichuela, repollo",
        "✅ Frutas enteras (no jugos): fresas, guayaba, mandarina, manzana, pera, durazno, mora, papaya",
        "✅ Cereales integrales: arroz integral, avena en hojuelas, quinua, pan integral 100%, arepa de maíz",
        "✅ Legumbres (2-3 veces/semana): frijoles, lentejas, garbanzos, arvejas — alta fibra y proteína vegetal",
        "✅ Proteínas magras: pollo sin piel, pescado de mar, atún en agua, sardina, claras de huevo",
        "✅ Lácteos descremados: leche descremada, yogur griego sin azúcar, kumis sin azúcar",
        "✅ Grasas saludables (con moderación): aguacate 1/4 diario, aceite de oliva, nueces, almendras",
        "✅ Bebidas: agua natural, agua con limón, té sin azúcar, café negro, aromáticas",
        "✅ Condimentos libres: ajo, cebolla, cilantro, limón, vinagre, especias sin sodio añadido",
    ]

    if objetivo == "reducir_glucosa":
        permitidos.insert(0, "✅ PRIORIDAD: alimentos de BAJO índice glucémico — legumbres, verduras, proteínas y grasas saludables en cada comida")
    elif objetivo == "perder_peso":
        permitidos.insert(0, "✅ PRIORIDAD: alimentos altos en proteína y fibra — mantienen saciedad y preservan masa muscular durante la pérdida de peso")

    evitar = [
        "❌ AZÚCARES: azúcar blanca, panela, miel, mermeladas, dulces, chocolates, postres",
        "❌ BEBIDAS AZUCARADAS: gaseosas, jugos industriales, refrescos, bebidas energizantes, agua de panela",
        "❌ HARINAS REFINADAS: pan blanco, arroz blanco en exceso, pasteles, galletas, donas, buñuelos",
        "❌ ULTRAPROCESADOS: embutidos, salchichas, nuggets, snacks, comidas rápidas, sopas instantáneas",
        "❌ FRITURAS: papa frita, chicharrón, pollo frito, empanadas fritas, margarinas, mantequilla",
        "❌ ALCOHOL: cerveza, aguardiente, vino, chicha — elevan glucosa y triglicéridos",
        "❌ FRUTAS DE ALTO IG en exceso: mango, uva, banano maduro, guanábana, zapote, melón — consumir 1 porción pequeña máximo",
        "❌ SALSAS Y ADEREZOS: kétchup, mayonesa, salsas de paquete, caldos en cubo — azúcar y sodio oculto",
    ]

    # Condiciones específicas
    if "Hipertensión" in condiciones:
        evitar.append("❌ SODIO EXTRA: embutidos, quesos maduros, enlatados, comidas de restaurante con sal visible")
    if "Colesterol alto" in condiciones:
        evitar.append("❌ GRASAS SATURADAS: carnes grasas, mantequilla, crema de leche, quesos enteros, coco")
    if "Triglicéridos altos" in condiciones:
        evitar.append("❌ CARBOHIDRATOS SIMPLES Y ALCOHOL: son la principal causa de triglicéridos altos, más que las grasas")
    if "Gota / ácido úrico" in condiciones:
        evitar.append("❌ PURINAS: vísceras (hígado, riñón, corazón), mariscos, anchovetas, carnes rojas en exceso")
    if "Enfermedad renal" in condiciones:
        evitar.append("❌ POTASIO ALTO (según estadio renal): papa, plátano, aguacate, tomate, naranja — consultar con nefrólogo")
        evitar.append("❌ FÓSFORO ALTO: lácteos en exceso, nueces, semillas, bebidas cola")

    return permitidos, evitar


# ============================================================
# FORMATEAR PLAN COMO TEXTO PARA BASE DE DATOS
# ============================================================

def formatear_plan_texto(plan: Dict) -> str:
    L = []
    rc = plan["resumen_clinico"]
    dm = rc["distribucion_macros"]

    L.append("=" * 65)
    L.append(f"  PLAN NUTRICIONAL SEMANAL — {plan['paciente'].upper()}")
    L.append("=" * 65)

    L.append(f"\n📊 RESUMEN CLÍNICO")
    L.append(f"  IMC: {rc['imc']} kg/m² — {rc['clasificacion_imc']}")
    L.append(f"  Nivel de riesgo: {rc['nivel_riesgo'].upper()}")
    L.append(f"  Calorías diarias objetivo: {rc['calorias_diarias']} kcal")
    L.append(f"  Distribución de macros:")
    L.append(f"    • Carbohidratos: {dm['carbohidratos_g']}g  ({dm['pct_carb']}%)")
    L.append(f"    • Proteínas:     {dm['proteinas_g']}g  ({dm['pct_prot']}%)")
    L.append(f"    • Grasas:        {dm['grasas_g']}g  ({dm['pct_gras']}%)")
    L.append(f"    • Fibra mínima:  {dm['fibra_g']}g/día")

    L.append("\n" + "=" * 65)
    L.append("  📅 PLAN SEMANAL DETALLADO")
    L.append("=" * 65)

    comidas_labels = {
        "desayuno":    "🌅 DESAYUNO",
        "merienda_am": "🍎 MERIENDA MAÑANA",
        "almuerzo":    "☀️  ALMUERZO",
        "merienda_pm": "🫐 MERIENDA TARDE",
        "cena":        "🌙 CENA",
    }

    for dia_plan in plan["plan_semanal"]:
        L.append(f"\n{'─' * 45}")
        L.append(f"  📆 {dia_plan['dia'].upper()}")
        L.append(f"{'─' * 45}")

        for key, label in comidas_labels.items():
            if key in dia_plan:
                c = dia_plan[key]
                t = c["totales"]
                L.append(f"\n  {label}: {c['nombre']}")
                for alim in c["alimentos"]:
                    L.append(f"    • {alim['nombre']}  —  {alim['porcion']}")
                L.append(f"    ↳ {t['calorias']} kcal | Carb {t['carbohidratos_g']}g | Prot {t['proteinas_g']}g | Gras {t['grasas_g']}g")

        td = dia_plan["total_dia"]
        L.append(f"\n  📊 TOTAL DÍA: {td['calorias']} kcal | Carb {td['carbohidratos_g']}g | Prot {td['proteinas_g']}g | Gras {td['grasas_g']}g")

    L.append("\n" + "=" * 65)
    L.append("  ✅ ALIMENTOS PERMITIDOS Y RECOMENDADOS")
    L.append("=" * 65)
    for item in plan["alimentos_permitidos"]:
        L.append(f"  {item}")

    L.append("\n" + "=" * 65)
    L.append("  ❌ ALIMENTOS A EVITAR")
    L.append("=" * 65)
    for item in plan["alimentos_evitar"]:
        L.append(f"  {item}")

    L.append("\n" + "=" * 65)
    L.append("  💡 RECOMENDACIONES CLÍNICAS PERSONALIZADAS")
    L.append("=" * 65)
    for i, rec in enumerate(plan["recomendaciones_clinicas"], 1):
        L.append(f"  {i}. {rec}")

    L.append("\n" + "=" * 65)
    L.append("  ⚕️  AVISO MÉDICO IMPORTANTE")
    L.append("=" * 65)
    L.append("  Plan generado con base en guías clínicas ADA 2024 y OMS.")
    L.append("  Calorías y porciones son estimaciones. Ajustar según tolerancia.")
    L.append("  NO reemplaza la consulta con médico o nutricionista certificado.")
    L.append("=" * 65)

    return "\n".join(L)
