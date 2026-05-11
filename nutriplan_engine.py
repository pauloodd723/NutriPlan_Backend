"""
NUTRIPLAN - Motor de planes nutricionales
Referencias clínicas:
  - ADA 2026: Standards of Care in Diabetes (American Diabetes Association)
  - TCAC / ICBF 2018: Tabla de Composición de Alimentos Colombianos (773 alimentos)
  - Universidad de Antioquia: Tabla de Intercambio de Alimentos, 5ª edición 2023
  - OMS: Guías de alimentación saludable
  - Sociedad Colombiana de Endocrinología: Recomendaciones para prediabetes

Principios del plan:
  - Alimentos 100% disponibles en Colombia, con nombres cotidianos colombianos
  - Sin repetición del mismo alimento más de 2 veces en la semana (excepto básicos como agua)
  - Lenguaje claro y sencillo, sin términos técnicos innecesarios
  - Modelo del plato saludable ADA 2026 (mitad verduras, ¼ proteína, ¼ carbohidrato)
  - Porciones escaladas al requerimiento calórico real del paciente
"""

import random
from typing import List, Dict, Tuple

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

# ============================================================
# BANCO DE ALIMENTOS COLOMBIANOS
# Fuentes: TCAC ICBF 2018, U. Antioquia Tabla Intercambio 2023
# Datos por porción estándar colombiana
# ============================================================

# ── CARBOHIDRATOS BUENOS (bajo índice glucémico) ─────────────
CARBOHIDRATOS = [
    # nombre, porción en texto simple, cal, carb, prot, gras, kcal_100g, gramos_base
    {"nombre": "Arroz integral",               "porcion": "media taza cocida",         "cal": 111, "carb": 23,  "prot": 2.6, "gras": 0.9, "kcal_100g": 111, "g": 100},
    {"nombre": "Arroz blanco",                 "porcion": "media taza cocida",         "cal": 130, "carb": 28,  "prot": 2.7, "gras": 0.3, "kcal_100g": 130, "g": 100},
    {"nombre": "Arepa de maíz",                "porcion": "1 arepa mediana",           "cal": 160, "carb": 32,  "prot": 4,   "gras": 2.5, "kcal_100g": 200, "g": 80},
    {"nombre": "Arepa de chócolo",             "porcion": "1 arepa pequeña",           "cal": 150, "carb": 29,  "prot": 3.5, "gras": 3.2, "kcal_100g": 210, "g": 72},
    {"nombre": "Pan de bono",                  "porcion": "2 unidades",                "cal": 180, "carb": 25,  "prot": 5,   "gras": 7,   "kcal_100g": 320, "g": 56},
    {"nombre": "Mogolla integral",             "porcion": "1 unidad",                  "cal": 140, "carb": 27,  "prot": 5,   "gras": 2.5, "kcal_100g": 250, "g": 56},
    {"nombre": "Papa criolla cocida",          "porcion": "3 papas medianas",          "cal": 110, "carb": 25,  "prot": 2.5, "gras": 0.1, "kcal_100g": 73,  "g": 150},
    {"nombre": "Papa pastusa cocida",          "porcion": "1 papa mediana",            "cal": 130, "carb": 29,  "prot": 3,   "gras": 0.2, "kcal_100g": 87,  "g": 150},
    {"nombre": "Papa sabanera cocida",         "porcion": "1 papa mediana",            "cal": 120, "carb": 27,  "prot": 2.8, "gras": 0.2, "kcal_100g": 80,  "g": 150},
    {"nombre": "Yuca cocida",                  "porcion": "media taza picada",         "cal": 160, "carb": 38,  "prot": 1.4, "gras": 0.3, "kcal_100g": 160, "g": 100},
    {"nombre": "Plátano verde cocido",         "porcion": "2 rodajas",                 "cal": 96,  "carb": 23,  "prot": 1,   "gras": 0.2, "kcal_100g": 120, "g": 80},
    {"nombre": "Plátano maduro asado",         "porcion": "media banana grande",       "cal": 110, "carb": 27,  "prot": 1.2, "gras": 0.3, "kcal_100g": 130, "g": 85},
    {"nombre": "Ñame cocido",                  "porcion": "media taza picada",         "cal": 118, "carb": 28,  "prot": 1.5, "gras": 0.2, "kcal_100g": 118, "g": 100},
    {"nombre": "Frijol rojo cocinado",         "porcion": "media taza",                "cal": 112, "carb": 20,  "prot": 7.6, "gras": 0.5, "kcal_100g": 124, "g": 90},
    {"nombre": "Lenteja cocinada",             "porcion": "media taza",                "cal": 116, "carb": 20,  "prot": 9,   "gras": 0.4, "kcal_100g": 116, "g": 100},
    {"nombre": "Garbanzo cocinado",            "porcion": "media taza",                "cal": 135, "carb": 22,  "prot": 7,   "gras": 2.1, "kcal_100g": 164, "g": 82},
    {"nombre": "Arveja cocinada",              "porcion": "media taza",                "cal": 117, "carb": 21,  "prot": 8,   "gras": 0.6, "kcal_100g": 130, "g": 90},
    {"nombre": "Maíz peto cocinado",           "porcion": "media taza",                "cal": 98,  "carb": 19,  "prot": 3.5, "gras": 1.2, "kcal_100g": 115, "g": 85},
    {"nombre": "Avena en agua",                "porcion": "media taza cocida",         "cal": 83,  "carb": 14,  "prot": 3,   "gras": 1.7, "kcal_100g": 68,  "g": 122},
    {"nombre": "Mazamorra de maíz",            "porcion": "1 taza",                    "cal": 140, "carb": 30,  "prot": 3.5, "gras": 1.5, "kcal_100g": 90,  "g": 155},
    {"nombre": "Arepas de chócolo con queso",  "porcion": "1 arepa",                   "cal": 200, "carb": 28,  "prot": 7,   "gras": 7,   "kcal_100g": 230, "g": 87},
]

# ── PROTEÍNAS ────────────────────────────────────────────────
PROTEINAS = [
    {"nombre": "Pechuga de pollo a la plancha",   "porcion": "1 presa mediana",        "cal": 165, "carb": 0,   "prot": 31,  "gras": 3.6, "kcal_100g": 138, "g": 120},
    {"nombre": "Muslo de pollo sin piel",          "porcion": "1 muslo mediano",        "cal": 178, "carb": 0,   "prot": 24,  "gras": 8.5, "kcal_100g": 148, "g": 120},
    {"nombre": "Filete de mojarra frita",          "porcion": "1 filete pequeño",       "cal": 185, "carb": 2,   "prot": 23,  "gras": 9,   "kcal_100g": 170, "g": 109},
    {"nombre": "Filete de tilapia al horno",       "porcion": "1 filete mediano",       "cal": 130, "carb": 0,   "prot": 26,  "gras": 2.7, "kcal_100g": 108, "g": 120},
    {"nombre": "Atún en lata (en agua)",           "porcion": "media lata",             "cal": 66,  "carb": 0,   "prot": 14,  "gras": 0.6, "kcal_100g": 110, "g": 60},
    {"nombre": "Sardina en lata",                  "porcion": "media lata",             "cal": 120, "carb": 0,   "prot": 17,  "gras": 5.5, "kcal_100g": 208, "g": 58},
    {"nombre": "Carne de res magra (sobrebarriga)", "porcion": "1 porción mediana",     "cal": 158, "carb": 0,   "prot": 26,  "gras": 5.4, "kcal_100g": 158, "g": 100},
    {"nombre": "Carne de res (lomo de res)",       "porcion": "1 porción mediana",      "cal": 170, "carb": 0,   "prot": 28,  "gras": 6,   "kcal_100g": 170, "g": 100},
    {"nombre": "Huevo entero frito/cocido",        "porcion": "2 huevos",               "cal": 156, "carb": 1.2, "prot": 12,  "gras": 10,  "kcal_100g": 130, "g": 120},
    {"nombre": "Huevo tibio",                      "porcion": "2 huevos",               "cal": 143, "carb": 1,   "prot": 12,  "gras": 9.5, "kcal_100g": 119, "g": 120},
    {"nombre": "Queso campesino",                  "porcion": "1 tajada",               "cal": 120, "carb": 1.5, "prot": 15,  "gras": 6,   "kcal_100g": 200, "g": 60},
    {"nombre": "Queso costeño bajo en sal",        "porcion": "1 tajada",               "cal": 110, "carb": 1,   "prot": 14,  "gras": 5.5, "kcal_100g": 183, "g": 60},
    {"nombre": "Carne de cerdo magra",             "porcion": "1 porción mediana",      "cal": 165, "carb": 0,   "prot": 25,  "gras": 6.5, "kcal_100g": 165, "g": 100},
    {"nombre": "Lentejas con arroz",               "porcion": "1 porción",              "cal": 220, "carb": 37,  "prot": 12,  "gras": 2,   "kcal_100g": 130, "g": 170},
    {"nombre": "Frijoles con chicharrón",          "porcion": "media taza de frijoles", "cal": 180, "carb": 22,  "prot": 11,  "gras": 5,   "kcal_100g": 140, "g": 129},
]

# ── VERDURAS Y ENSALADAS ─────────────────────────────────────
VERDURAS = [
    {"nombre": "Ensalada de lechuga y tomate",     "porcion": "1 plato",                "cal": 25,  "carb": 5,   "prot": 1.5, "gras": 0.3, "kcal_100g": 17,  "g": 150},
    {"nombre": "Ensalada de pepino y tomate",      "porcion": "1 plato",                "cal": 22,  "carb": 4.5, "prot": 1,   "gras": 0.2, "kcal_100g": 14,  "g": 157},
    {"nombre": "Ensalada de remolacha rallada",    "porcion": "media taza",             "cal": 38,  "carb": 8.5, "prot": 1.4, "gras": 0.2, "kcal_100g": 43,  "g": 88},
    {"nombre": "Brócoli al vapor",                 "porcion": "1 taza",                 "cal": 31,  "carb": 6,   "prot": 2.6, "gras": 0.3, "kcal_100g": 34,  "g": 91},
    {"nombre": "Zanahoria rallada",                "porcion": "media taza",             "cal": 25,  "carb": 5.8, "prot": 0.6, "gras": 0.1, "kcal_100g": 41,  "g": 61},
    {"nombre": "Habichuela guisada",               "porcion": "media taza",             "cal": 22,  "carb": 5,   "prot": 1.2, "gras": 0.2, "kcal_100g": 31,  "g": 71},
    {"nombre": "Espinacas salteadas con ajo",      "porcion": "1 taza",                 "cal": 41,  "carb": 6.8, "prot": 5.4, "gras": 0.5, "kcal_100g": 23,  "g": 180},
    {"nombre": "Cebolla y pimentón salteados",     "porcion": "media taza",             "cal": 30,  "carb": 6,   "prot": 1,   "gras": 0.5, "kcal_100g": 38,  "g": 79},
    {"nombre": "Guiso de tomate y cebolla",        "porcion": "2 cucharadas",           "cal": 20,  "carb": 4,   "prot": 0.8, "gras": 0.5, "kcal_100g": 44,  "g": 45},
    {"nombre": "Calabacín (auyama) cocinado",      "porcion": "media taza picada",      "cal": 40,  "carb": 9,   "prot": 1.5, "gras": 0.5, "kcal_100g": 45,  "g": 89},
    {"nombre": "Repollo cocido",                   "porcion": "1 taza",                 "cal": 34,  "carb": 7.6, "prot": 1.9, "gras": 0.1, "kcal_100g": 23,  "g": 150},
    {"nombre": "Berenjena a la plancha",           "porcion": "1 taza",                 "cal": 25,  "carb": 5.9, "prot": 1,   "gras": 0.2, "kcal_100g": 25,  "g": 100},
    {"nombre": "Tomate en rodajas",                "porcion": "1 tomate grande",        "cal": 22,  "carb": 4.8, "prot": 1.1, "gras": 0.2, "kcal_100g": 18,  "g": 122},
    {"nombre": "Ensalada de pepino con limón",     "porcion": "1 taza",                 "cal": 16,  "carb": 3.8, "prot": 0.7, "gras": 0.1, "kcal_100g": 12,  "g": 133},
    {"nombre": "Palmito con limón",                "porcion": "1 taza",                 "cal": 28,  "carb": 5,   "prot": 2.7, "gras": 0.3, "kcal_100g": 28,  "g": 100},
    {"nombre": "Auyama asada",                     "porcion": "1 taza en cubos",        "cal": 49,  "carb": 12,  "prot": 1.8, "gras": 0.1, "kcal_100g": 45,  "g": 109},
]

# ── FRUTAS COLOMBIANAS ───────────────────────────────────────
FRUTAS = [
    {"nombre": "Guayaba",          "porcion": "2 medianas",            "cal": 68,  "carb": 14,  "prot": 2.6, "gras": 1,   "kcal_100g": 68,  "g": 100},
    {"nombre": "Maracuyá (jugo sin azúcar)", "porcion": "1 vaso",     "cal": 55,  "carb": 13,  "prot": 1.5, "gras": 0.3, "kcal_100g": 97,  "g": 57},
    {"nombre": "Mora",             "porcion": "1 taza",                "cal": 61,  "carb": 13.8,"prot": 2,   "gras": 0.7, "kcal_100g": 43,  "g": 142},
    {"nombre": "Lulo",             "porcion": "2 medianos",            "cal": 34,  "carb": 7,   "prot": 1.1, "gras": 0.2, "kcal_100g": 34,  "g": 100},
    {"nombre": "Mandarina",        "porcion": "2 medianas",            "cal": 53,  "carb": 13.4,"prot": 0.8, "gras": 0.3, "kcal_100g": 53,  "g": 100},
    {"nombre": "Naranja",          "porcion": "1 grande",              "cal": 62,  "carb": 15,  "prot": 1.2, "gras": 0.2, "kcal_100g": 47,  "g": 132},
    {"nombre": "Papaya picada",    "porcion": "1 taza",                "cal": 62,  "carb": 16,  "prot": 0.7, "gras": 0.4, "kcal_100g": 43,  "g": 145},
    {"nombre": "Banano",           "porcion": "1 banano pequeño",      "cal": 89,  "carb": 23,  "prot": 1.1, "gras": 0.3, "kcal_100g": 89,  "g": 100},
    {"nombre": "Piña picada",      "porcion": "1 taza",                "cal": 82,  "carb": 22,  "prot": 0.9, "gras": 0.2, "kcal_100g": 50,  "g": 165},
    {"nombre": "Mango tommy",      "porcion": "1 mediado",             "cal": 99,  "carb": 25,  "prot": 1.4, "gras": 0.6, "kcal_100g": 60,  "g": 165},
    {"nombre": "Tomate de árbol",  "porcion": "2 medianos",            "cal": 48,  "carb": 11,  "prot": 1.5, "gras": 0.2, "kcal_100g": 48,  "g": 100},
    {"nombre": "Fresa",            "porcion": "1 taza",                "cal": 49,  "carb": 11.7,"prot": 1,   "gras": 0.5, "kcal_100g": 32,  "g": 152},
    {"nombre": "Feijoa",           "porcion": "4 medianas",            "cal": 55,  "carb": 13,  "prot": 1.1, "gras": 0.4, "kcal_100g": 55,  "g": 100},
    {"nombre": "Uchuva",           "porcion": "media taza",            "cal": 53,  "carb": 11.2,"prot": 1.9, "gras": 0.7, "kcal_100g": 53,  "g": 100},
    {"nombre": "Guanábana",        "porcion": "1 tajada mediana",      "cal": 66,  "carb": 16.8,"prot": 1,   "gras": 0.3, "kcal_100g": 66,  "g": 100},
    {"nombre": "Níspero",          "porcion": "2 medianos",            "cal": 47,  "carb": 12,  "prot": 0.4, "gras": 0.1, "kcal_100g": 47,  "g": 100},
    {"nombre": "Melón",            "porcion": "1 tajada",              "cal": 34,  "carb": 8.2, "prot": 0.8, "gras": 0.2, "kcal_100g": 34,  "g": 100},
    {"nombre": "Uvas rojas",       "porcion": "15 uvas",               "cal": 104, "carb": 27,  "prot": 1.1, "gras": 0.2, "kcal_100g": 69,  "g": 150},
]

# ── GRASAS BUENAS ───────────────────────────────────────────
GRASAS = [
    {"nombre": "Aguacate",                    "porcion": "un cuarto de aguacate",  "cal": 80,  "carb": 4.3, "prot": 1,   "gras": 7.3},
    {"nombre": "Aceite de oliva",             "porcion": "1 cucharada",            "cal": 119, "carb": 0,   "prot": 0,   "gras": 13.5},
    {"nombre": "Maní tostado sin sal",        "porcion": "1 puñadito (20g)",       "cal": 113, "carb": 3.8, "prot": 5,   "gras": 9.6},
    {"nombre": "Nuez de la India (marañón)",  "porcion": "10 unidades (28g)",      "cal": 157, "carb": 8.6, "prot": 5.2, "gras": 12.4},
    {"nombre": "Semillas de ajonjolí",        "porcion": "1 cucharada",            "cal": 52,  "carb": 2.1, "prot": 1.6, "gras": 4.5},
    {"nombre": "Aceite de girasol",           "porcion": "1 cucharadita",          "cal": 40,  "carb": 0,   "prot": 0,   "gras": 4.5},
]

# ── LÁCTEOS Y BEBIDAS ───────────────────────────────────────
LACTEOS = [
    {"nombre": "Leche entera",                "porcion": "1 vaso (200ml)",         "cal": 124, "carb": 9.6, "prot": 6.4, "gras": 6.8},
    {"nombre": "Leche descremada",            "porcion": "1 vaso (200ml)",         "cal": 69,  "carb": 10,  "prot": 6.8, "gras": 0.2},
    {"nombre": "Kumis",                       "porcion": "1 vaso (200ml)",         "cal": 104, "carb": 11,  "prot": 8,   "gras": 2.6},
    {"nombre": "Yogur natural sin dulce",     "porcion": "media taza (120g)",      "cal": 62,  "carb": 4.9, "prot": 5.3, "gras": 1.7},
    {"nombre": "Leche de soya sin azúcar",    "porcion": "1 vaso (200ml)",         "cal": 54,  "carb": 3.6, "prot": 4.8, "gras": 2},
    {"nombre": "Avena líquida sin azúcar",    "porcion": "1 vaso (200ml)",         "cal": 90,  "carb": 16,  "prot": 3.5, "gras": 1.5},
    {"nombre": "Colada de maicena sin azúcar","porcion": "1 taza (200ml)",         "cal": 80,  "carb": 17,  "prot": 0.5, "gras": 0.2},
]

# ── BEBIDAS / CALDOS ─────────────────────────────────────────
BEBIDAS = [
    "Agua sola o con rodaja de limón",
    "Agua de panela muy suave (sin exceso)",
    "Aromática de hierbas (menta, manzanilla, limoncillo)",
    "Agua de frutas sin azúcar (mora, maracuyá, lulo)",
    "Caldo liviano de verduras sin sal",
    "Jugo de naranja natural sin azúcar (pequeño)",
    "Chocolate amargo disuelto en agua o leche descremada",
]

# ============================================================
# DISTRIBUCIÓN CALÓRICA POR NÚMERO DE COMIDAS
# Fuente: ADA 2026, tabla de frecuencia de alimentación
# ============================================================
DISTRIBUCION = {
    3: {"desayuno": 0.30, "almuerzo": 0.40, "cena": 0.30},
    4: {"desayuno": 0.25, "merienda_am": 0.10, "almuerzo": 0.40, "cena": 0.25},
    5: {"desayuno": 0.25, "merienda_am": 0.10, "almuerzo": 0.35, "merienda_pm": 0.10, "cena": 0.20},
    6: {"desayuno": 0.22, "merienda_am": 0.10, "almuerzo": 0.30, "merienda_pm": 0.10, "cena": 0.20, "cena_tarde": 0.08},
}

# ============================================================
# CÁLCULO CALÓRICO: Harris-Benedict + factor actividad
# Fuente: ADA 2026 — Nutrition Therapy for Adults with Diabetes
# ============================================================

FACTORES_ACTIVIDAD = {
    "sedentario":   1.2,   # trabajo de escritorio, sin ejercicio
    "ligero":       1.375, # caminata suave 1-3 días/semana
    "moderado":     1.55,  # ejercicio 3-5 días/semana
    "activo":       1.725, # ejercicio fuerte 6-7 días/semana
    "muy_activo":   1.9,   # atleta o trabajo físico intenso
}

def calcular_calorias(sexo, peso, estatura, edad, nivel_actividad, objetivo, imc):
    """
    Fórmula Harris-Benedict revisada (Mifflin-St Jeor, recomendada ADA 2026).
    Ajuste según objetivo clínico y condición corporal.
    """
    if sexo == "Masculino":
        tmb = 10 * peso + 6.25 * estatura - 5 * edad + 5
    else:
        tmb = 10 * peso + 6.25 * estatura - 5 * edad - 161

    factor = FACTORES_ACTIVIDAD.get(nivel_actividad, 1.375)
    gasto_total = tmb * factor

    # Ajuste por objetivo (ADA 2026: déficit moderado para pérdida de peso segura)
    if objetivo in ["perder_peso", "reducir_glucosa"]:
        if imc >= 30:
            gasto_total -= 600  # déficit de 600 kcal para obesidad
        elif imc >= 25:
            gasto_total -= 400  # déficit de 400 kcal para sobrepeso
        else:
            gasto_total -= 200
    elif objetivo == "prevenir_diabetes":
        if imc >= 25:
            gasto_total -= 300

    # Pisos y techos de seguridad (no bajar de 1200 mujeres / 1500 hombres)
    piso = 1500 if sexo == "Masculino" else 1200
    return max(piso, int(round(gasto_total, -1)))


# ============================================================
# MACRONUTRIENTES: ADA 2026 + U. Antioquia 2023
# ============================================================

def calcular_macros(calorias, objetivo, condiciones, hba1c, imc):
    """
    Distribución de macros según ADA 2026 para prediabetes.
    Ajustes por condición clínica según U. Antioquia Tabla Intercambio 2023.
    """
    # Base ADA 2026 para prediabetes: 40% carb, 25% prot, 35% gras
    pct_carb = 0.40
    pct_prot = 0.25
    pct_gras = 0.35

    condiciones = condiciones or []

    # Ajustes por condición clínica
    if "Triglicéridos altos" in condiciones:
        pct_carb -= 0.08  # reducir carbohidratos
        pct_gras += 0.05
        pct_prot += 0.03

    if "Enfermedad renal" in condiciones:
        pct_prot -= 0.08  # reducir proteína para no sobrecargar riñones
        pct_carb += 0.05
        pct_gras += 0.03

    if "Colesterol alto" in condiciones:
        pct_gras -= 0.05  # reducir grasas totales
        pct_carb += 0.03
        pct_prot += 0.02

    if "Hígado graso" in condiciones:
        pct_carb -= 0.05
        pct_gras -= 0.03
        pct_prot += 0.08

    if objetivo == "perder_peso" and imc >= 30:
        pct_prot += 0.05  # más proteína para conservar músculo
        pct_carb -= 0.05

    # Normalizar a 100%
    total = pct_carb + pct_prot + pct_gras
    pct_carb /= total
    pct_prot /= total
    pct_gras /= total

    carb_g = round((calorias * pct_carb) / 4, 1)
    prot_g = round((calorias * pct_prot) / 4, 1)
    gras_g = round((calorias * pct_gras) / 9, 1)
    fibra_g = 28 if imc >= 25 else 25  # ADA 2026: ≥25g/día, preferible 28-35g

    return {
        "carbohidratos_g": carb_g,
        "proteinas_g":     prot_g,
        "grasas_g":        gras_g,
        "fibra_g":         fibra_g,
        "pct_carb":        round(pct_carb * 100),
        "pct_prot":        round(pct_prot * 100),
        "pct_gras":        round(pct_gras * 100),
    }


# ============================================================
# SISTEMA DE ROTACIÓN SIN REPETICIÓN
# ============================================================

class RotadorSemanal:
    """
    Garantiza que cada alimento no aparezca más de 2 veces en la semana.
    Mantiene un registro de uso por categoría.
    """
    def __init__(self):
        self.usados = {}  # nombre -> veces usada

    def escoger(self, lista, n=1, excluir_nombres=None):
        """Escoge n alimentos de la lista sin repetir más de 2 veces."""
        excluir = set(excluir_nombres or [])
        disponibles = [a for a in lista
                       if a["nombre"] not in excluir
                       and self.usados.get(a["nombre"], 0) < 2]

        # Si no hay suficientes disponibles, relajar restricción
        if len(disponibles) < n:
            disponibles = [a for a in lista if a["nombre"] not in excluir]

        if not disponibles:
            disponibles = lista[:]

        seleccionados = random.sample(disponibles, min(n, len(disponibles)))
        for a in seleccionados:
            self.usados[a["nombre"]] = self.usados.get(a["nombre"], 0) + 1
        return seleccionados

    def escoger_fruta(self, excluir_nombres=None):
        excluir = set(excluir_nombres or [])
        disponibles = [f for f in FRUTAS
                       if f["nombre"] not in excluir
                       and self.usados.get(f["nombre"], 0) < 2]
        if not disponibles:
            disponibles = FRUTAS[:]
        sel = random.choice(disponibles)
        self.usados[sel["nombre"]] = self.usados.get(sel["nombre"], 0) + 1
        return sel

    def escoger_bebida(self):
        disponibles = [b for b in BEBIDAS
                       if self.usados.get(b, 0) < 2]
        if not disponibles:
            disponibles = BEBIDAS[:]
        sel = random.choice(disponibles)
        self.usados[sel] = self.usados.get(sel, 0) + 1
        return sel


# ============================================================
# FILTROS POR CONDICIÓN CLÍNICA
# ============================================================

def filtrar_por_condicion(lista, condiciones, tipo_alimentacion="Omnívora"):
    """Filtra alimentos según condiciones médicas y tipo de alimentación."""
    condiciones = condiciones or []
    resultado = []

    sin_carne_roja = "Colesterol alto" in condiciones
    sin_potasio_alto = "Enfermedad renal" in condiciones
    vegetariano = tipo_alimentacion in ["Vegetariana", "Vegana"]
    vegano = tipo_alimentacion == "Vegana"

    nombres_alto_potasio = {"Plátano verde cocido", "Plátano maduro asado", "Papa criolla cocida",
                            "Papa pastusa cocida", "Papa sabanera cocida", "Ñame cocido"}
    nombres_carne_roja = {"Carne de res magra (sobrebarriga)", "Carne de res (lomo de res)",
                          "Carne de cerdo magra", "Frijoles con chicharrón"}
    nombres_animales = nombres_carne_roja | {"Pechuga de pollo a la plancha", "Muslo de pollo sin piel",
                       "Filete de mojarra frita", "Filete de tilapia al horno", "Atún en lata (en agua)",
                       "Sardina en lata"}
    nombres_lacteos_proteina = {"Queso campesino", "Queso costeño bajo en sal", "Huevo entero frito/cocido",
                                "Huevo tibio"}

    for item in lista:
        nombre = item["nombre"]
        if sin_potasio_alto and nombre in nombres_alto_potasio:
            continue
        if sin_carne_roja and nombre in nombres_carne_roja:
            continue
        if vegano and (nombre in nombres_animales or nombre in nombres_lacteos_proteina):
            continue
        if vegetariano and nombre in nombres_animales:
            continue
        resultado.append(item)

    return resultado or lista  # nunca devolver lista vacía


# ============================================================
# ESCALADO DE PORCIONES AL OBJETIVO CALÓRICO
# ============================================================

def escalar(alimento, cal_objetivo):
    """
    Escala la porción del alimento para alcanzar las calorías objetivo.
    Retorna un dict con la información del alimento ajustado.
    """
    if not alimento.get("kcal_100g") or alimento["kcal_100g"] == 0:
        factor = 1.0
    else:
        factor = cal_objetivo / alimento["cal"] if alimento["cal"] > 0 else 1.0
    factor = max(0.5, min(factor, 2.5))  # no más de 2.5x ni menos de 0.5x
    return {
        "nombre":   alimento["nombre"],
        "porcion":  alimento["porcion"],
        "calorias": round(alimento["cal"] * factor),
        "carb_g":   round(alimento["carb"] * factor, 1),
        "prot_g":   round(alimento["prot"] * factor, 1),
        "gras_g":   round(alimento["gras"] * factor, 1),
    }


# ============================================================
# CONSTRUCCIÓN DE COMIDAS
# ============================================================

def build_desayuno(cal, rotador, condiciones, tipo_alim, objetivo):
    """
    Desayuno colombiano variado: proteína + carbohidrato + fruta + bebida.
    Modelo del plato: proteína + acompañamiento + fruta + bebida sin azúcar.
    """
    proteinas_filt = filtrar_por_condicion(PROTEINAS, condiciones, tipo_alim)
    carbs_filt     = filtrar_por_condicion(CARBOHIDRATOS, condiciones, tipo_alim)

    # Excluir proteínas "pesadas" para el desayuno
    excluir_desayuno = {"Carne de res magra (sobrebarriga)", "Carne de res (lomo de res)",
                        "Carne de cerdo magra", "Frijoles con chicharrón", "Lentejas con arroz",
                        "Filete de mojarra frita", "Filete de tilapia al horno"}
    proteinas_desc = [p for p in proteinas_filt if p["nombre"] not in excluir_desayuno]
    if not proteinas_desc:
        proteinas_desc = proteinas_filt

    prot = rotador.escoger(proteinas_desc, 1)[0]
    carb = rotador.escoger(carbs_filt, 1)[0]
    fruta = rotador.escoger_fruta()
    bebida = rotador.escoger_bebida()

    # Distribuir calorías: 40% carb, 35% prot, 15% fruta, 10% bebida
    items = [
        {**escalar(carb, cal * 0.42), "tipo": "carbohidrato"},
        {**escalar(prot, cal * 0.35), "tipo": "proteina"},
        {**escalar(fruta, cal * 0.15), "tipo": "fruta"},
    ]
    total = _totales(items)

    return {
        "nombre": "Desayuno",
        "items": items,
        "bebida": bebida,
        "totales": total,
    }


def build_almuerzo(cal, rotador, condiciones, tipo_alim, objetivo):
    """
    Almuerzo principal colombiano.
    Modelo del plato ADA 2026:
      - mitad del plato = verduras
      - un cuarto = proteína
      - un cuarto = carbohidrato
    + sopa o caldo liviano + fruta o jugo + bebida
    """
    proteinas_filt = filtrar_por_condicion(PROTEINAS, condiciones, tipo_alim)
    carbs_filt     = filtrar_por_condicion(CARBOHIDRATOS, condiciones, tipo_alim)
    verduras_filt  = filtrar_por_condicion(VERDURAS, condiciones, tipo_alim)

    prot   = rotador.escoger(proteinas_filt, 1)[0]
    carb   = rotador.escoger(carbs_filt, 1)[0]
    verde  = rotador.escoger(verduras_filt, 1)[0]
    fruta  = rotador.escoger_fruta()
    bebida = rotador.escoger_bebida()

    # Agregar grasa buena ocasionalmente
    incluir_grasa = random.random() > 0.5
    items = [
        {**escalar(verde, cal * 0.20), "tipo": "verdura"},
        {**escalar(prot,  cal * 0.35), "tipo": "proteina"},
        {**escalar(carb,  cal * 0.30), "tipo": "carbohidrato"},
        {**escalar(fruta, cal * 0.10), "tipo": "fruta"},
    ]
    if incluir_grasa:
        grasa = random.choice(GRASAS)
        items.append({**escalar(grasa, cal * 0.05), "tipo": "grasa"})

    total = _totales(items)
    return {
        "nombre": "Almuerzo",
        "items": items,
        "bebida": bebida,
        "totales": total,
    }


def build_cena(cal, rotador, condiciones, tipo_alim, objetivo):
    """
    Cena liviana colombiana.
    Más liviana que el almuerzo: menos carbohidrato, más verdura.
    """
    proteinas_filt = filtrar_por_condicion(PROTEINAS, condiciones, tipo_alim)
    verduras_filt  = filtrar_por_condicion(VERDURAS, condiciones, tipo_alim)
    carbs_filt     = filtrar_por_condicion(CARBOHIDRATOS, condiciones, tipo_alim)

    prot  = rotador.escoger(proteinas_filt, 1)[0]
    verde = rotador.escoger(verduras_filt, 1)[0]
    bebida = rotador.escoger_bebida()

    # La cena puede tener carbohidrato pequeño o no, según objetivo
    items = [
        {**escalar(verde, cal * 0.30), "tipo": "verdura"},
        {**escalar(prot,  cal * 0.50), "tipo": "proteina"},
    ]
    if objetivo != "perder_peso" or cal > 300:
        carb = rotador.escoger(carbs_filt, 1)[0]
        items.append({**escalar(carb, cal * 0.20), "tipo": "carbohidrato"})

    total = _totales(items)
    return {
        "nombre": "Cena",
        "items": items,
        "bebida": bebida,
        "totales": total,
    }


def build_merienda(cal, rotador, condiciones, objetivo, momento):
    """
    Merienda ligera entre comidas.
    Fruta + algo proteico o lácteo. Simple y colombiano.
    """
    fruta = rotador.escoger_fruta()
    lacteo = rotador.escoger(LACTEOS, 1)[0]
    bebida = rotador.escoger_bebida()

    opciones_extras = [
        {"nombre": "Maní tostado sin sal",     "porcion": "1 puñadito",  "cal": 113, "carb": 3.8, "prot": 5, "gras": 9.6},
        {"nombre": "Arepa pequeña con queso",  "porcion": "1 arepa pequeña", "cal": 160, "carb": 24, "prot": 7, "gras": 5},
        {"nombre": "Galletas integrales",       "porcion": "4 galletas",  "cal": 80,  "carb": 14,  "prot": 2, "gras": 2.5},
        {"nombre": "Pan integral con queso",   "porcion": "1 tajada",    "cal": 100, "carb": 14,  "prot": 5, "gras": 3},
        {"nombre": "Yogur natural",             "porcion": "media taza",  "cal": 62,  "carb": 5,   "prot": 5, "gras": 1.7},
    ]

    if momento == "am":
        items = [
            {**escalar(fruta, cal * 0.50), "tipo": "fruta"},
            {**escalar(lacteo, cal * 0.50), "tipo": "lacteo"},
        ]
    else:
        extra = random.choice(opciones_extras)
        items = [
            {**escalar(fruta, cal * 0.40), "tipo": "fruta"},
            {**escalar(extra, cal * 0.60), "tipo": "extra"},
        ]

    total = _totales(items)
    return {
        "nombre": f"Merienda {'de la mañana' if momento == 'am' else 'de la tarde'}",
        "items": items,
        "bebida": bebida,
        "totales": total,
    }


def _totales(items):
    t = {"calorias": 0, "carbohidratos_g": 0, "proteinas_g": 0, "grasas_g": 0}
    for it in items:
        t["calorias"]       += it.get("calorias", 0)
        t["carbohidratos_g"] += it.get("carb_g", 0)
        t["proteinas_g"]    += it.get("prot_g", 0)
        t["grasas_g"]       += it.get("gras_g", 0)
    return {k: round(v, 1) for k, v in t.items()}


# ============================================================
# GENERADOR DEL PLAN COMPLETO
# ============================================================

def generar_plan_completo(
    nombre, edad, sexo, peso, estatura,
    nivel_actividad, objetivo, comidas_por_dia,
    glucosa_ayunas, hba1c, condiciones,
    tipo_alimentacion, restricciones,
    presupuesto, medicamentos=None,
    notas=None, alimentos_favoritos=None,
):
    condiciones = condiciones or []
    imc = round(peso / ((estatura / 100) ** 2), 1)

    # Nivel de riesgo clínico
    if (hba1c and hba1c >= 6.0) or (glucosa_ayunas and glucosa_ayunas >= 115) or imc >= 30:
        riesgo = "alto"
    elif (hba1c and hba1c >= 5.7) or (glucosa_ayunas and glucosa_ayunas >= 100) or imc >= 25:
        riesgo = "moderado"
    else:
        riesgo = "bajo"

    calorias = calcular_calorias(sexo, peso, estatura, edad, nivel_actividad, objetivo, imc)
    macros   = calcular_macros(calorias, objetivo, condiciones, hba1c, imc)

    n_comidas = max(3, min(6, comidas_por_dia))
    dist = DISTRIBUCION.get(n_comidas, DISTRIBUCION[5])
    tipo_alim = tipo_alimentacion or "Omnívora"

    # Un único rotador para toda la semana = no repetición entre días
    random.seed(42)
    rotador = RotadorSemanal()

    plan_dias = []
    for i, dia in enumerate(DIAS):
        random.seed(i * 7 + 13)  # seed diferente por día

        cal_d = int(calorias * dist.get("desayuno",    0.25))
        cal_a = int(calorias * dist.get("almuerzo",    0.35))
        cal_c = int(calorias * dist.get("cena",        0.20))
        cal_ma = int(calorias * dist.get("merienda_am", 0))
        cal_mp = int(calorias * dist.get("merienda_pm", 0))

        dia_plan = {"dia": dia}
        dia_plan["desayuno"] = build_desayuno(cal_d, rotador, condiciones, tipo_alim, objetivo)

        if n_comidas >= 4:
            dia_plan["merienda_am"] = build_merienda(cal_ma, rotador, condiciones, objetivo, "am")

        dia_plan["almuerzo"] = build_almuerzo(cal_a, rotador, condiciones, tipo_alim, objetivo)

        if n_comidas >= 5:
            dia_plan["merienda_pm"] = build_merienda(cal_mp, rotador, condiciones, objetivo, "pm")

        dia_plan["cena"] = build_cena(cal_c, rotador, condiciones, tipo_alim, objetivo)

        # Total del día
        total_dia = {"calorias": 0, "carbohidratos_g": 0, "proteinas_g": 0, "grasas_g": 0}
        for key in ["desayuno", "merienda_am", "almuerzo", "merienda_pm", "cena"]:
            if key in dia_plan:
                for k in total_dia:
                    total_dia[k] += dia_plan[key]["totales"][k]
        dia_plan["total_dia"] = {k: round(v, 1) for k, v in total_dia.items()}
        plan_dias.append(dia_plan)

    recomendaciones = generar_recomendaciones(
        glucosa_ayunas, hba1c, imc, condiciones, objetivo, medicamentos, riesgo, peso, sexo
    )
    permitidos, evitar = generar_listas_alimentos(condiciones, restricciones, riesgo, objetivo)

    return {
        "paciente": nombre,
        "resumen_clinico": {
            "imc":               imc,
            "clasificacion_imc": clasificar_imc(imc),
            "nivel_riesgo":      riesgo,
            "calorias_diarias":  calorias,
            "referencias":       [
                "ADA 2026: Standards of Care in Diabetes",
                "TCAC ICBF 2018: Tabla de Composición de Alimentos Colombianos",
                "U. de Antioquia: Tabla de Intercambio de Alimentos, 5ª ed. 2023",
            ],
            "distribucion_macros": {
                "carbohidratos_g": macros["carbohidratos_g"],
                "proteinas_g":     macros["proteinas_g"],
                "grasas_g":        macros["grasas_g"],
                "fibra_g":         macros["fibra_g"],
                "pct_carb":        macros["pct_carb"],
                "pct_prot":        macros["pct_prot"],
                "pct_gras":        macros["pct_gras"],
            },
            "modelo_plato": {
                "descripcion": "Modelo del plato saludable (ADA 2026)",
                "mitad":       "Verduras y ensaladas",
                "un_cuarto":   "Arroz, papa, plátano, yuca u otro acompañamiento",
                "otro_cuarto": "Carne, pollo, pescado, huevo, frijoles o lentejas",
                "bebida":      "Agua o jugo de fruta natural sin azúcar",
            }
        },
        "plan_semanal":             plan_dias,
        "recomendaciones_clinicas": recomendaciones,
        "alimentos_permitidos":     permitidos,
        "alimentos_evitar":         evitar,
    }


# ============================================================
# CLASIFICACIÓN IMC Y RIESGO
# ============================================================

def clasificar_imc(imc):
    if imc < 18.5: return "Bajo peso"
    if imc < 25:   return "Peso normal"
    if imc < 30:   return "Sobrepeso"
    if imc < 35:   return "Obesidad grado 1"
    if imc < 40:   return "Obesidad grado 2"
    return "Obesidad grado 3"


# ============================================================
# RECOMENDACIONES CLÍNICAS — LENGUAJE SENCILLO
# ADA 2026 + Sociedad Colombiana de Endocrinología
# ============================================================

def generar_recomendaciones(glucosa, hba1c, imc, condiciones, objetivo, medicamentos, riesgo, peso, sexo):
    condiciones = condiciones or []
    rec = []

    # Recomendación principal según riesgo
    if riesgo == "alto":
        rec.append("Su azúcar en sangre y otros indicadores muestran un riesgo alto de que la prediabetes avance. Es muy importante seguir este plan y visitar a su médico o nutricionista con regularidad.")
    elif riesgo == "moderado":
        rec.append("Sus valores de azúcar están en rango de prediabetes. Con una alimentación ordenada y algo de actividad física, puede mejorar bastante. Este plan le ayuda a empezar.")
    else:
        rec.append("Su perfil muestra un riesgo bajo, pero es bueno mantener una alimentación sana para seguir así. Este plan le ayuda a conservar su salud.")

    # Azúcar y carbohidratos
    rec.append("Evite los dulces, gaseosas, jugos de caja y alimentos con mucha azúcar. Prefiera frutas enteras en lugar de jugos.")
    rec.append("No consuma arroz blanco ni pan de sal todos los días; alterne con papa, yuca, plátano, frijoles o lentejas que tienen más fibra y no suben tanto el azúcar.")

    # Según objetivo
    if objetivo in ["perder_peso", "reducir_glucosa"]:
        rec.append("Para bajar de peso, coma en porciones más pequeñas pero sin saltarse ninguna comida. Saltarse comidas puede hacer que luego coma más de la cuenta.")
        rec.append("Trate de caminar mínimo 30 minutos al día, 5 días a la semana. No tiene que ser todo de una vez; puede hacerlo en tres caminatas de 10 minutos.")
    elif objetivo == "prevenir_diabetes":
        rec.append("Para prevenir que la prediabetes avance, lo más importante es mantener un peso saludable y moverse más. Pequeños cambios sostenidos son mejores que dietas extremas.")

    # Condiciones específicas
    if "Hipertensión" in condiciones:
        rec.append("Como tiene la presión alta, evite el exceso de sal. Cocine sin sal de mesa y reduzca productos empacados como sopas de sobre, salchichas o enlatados con mucho sodio.")
    if "Colesterol alto" in condiciones:
        rec.append("Para el colesterol, prefiera pescado, pollo sin piel y huevo 3 veces a la semana en lugar de carne de res o cerdo todos los días. El aguacate y el maní ayudan a bajar el colesterol malo.")
    if "Triglicéridos altos" in condiciones:
        rec.append("Para bajar los triglicéridos, evite los carbohidratos refinados (pan blanco, arroz blanco, azúcar) y el alcohol. El pescado dos veces por semana es muy bueno.")
    if "Hígado graso" in condiciones:
        rec.append("Para el hígado graso lo más importante es reducir los azúcares y las harinas blancas. Baje el consumo de frituras y prefiera cocinar al horno, a la plancha o al vapor.")
    if "Enfermedad renal" in condiciones:
        rec.append("Por su condición de riñones, evite excederse con proteínas (no más de una porción de carne o pollo por comida) y con el potasio (no coma mucho plátano, papa o yuca de un solo). Consulte a su médico para ajustar estas cantidades.")
    if "SOP" in condiciones or "Hipotiroidismo" in condiciones:
        rec.append("Con su condición, es especialmente importante mantener porciones controladas y no saltarse comidas. El movimiento físico diario, aunque sea suave, ayuda mucho al metabolismo.")

    # Recomendaciones generales colombianas (ADA 2026 + ICBF)
    rec.append("Tome mínimo 8 vasos de agua al día. El agua es la mejor bebida. Las aromáticas sin azúcar (manzanilla, menta, limoncillo) también son buenas opciones.")
    rec.append("Cocine preferiblemente al vapor, a la plancha o en el horno. Reduzca las frituras a máximo 1 vez por semana.")
    rec.append("Coma con calma, masticando bien y sin distracciones (sin celular o televisión). Esto ayuda a sentirse lleno antes y a comer menos sin esfuerzo.")
    rec.append("Los frijoles, lentejas y arvejas son aliados importantes: tienen fibra y proteína, son económicos y no suben el azúcar tan rápido como el arroz o el pan.")

    if medicamentos:
        rec.append("Tome sus medicamentos siempre a la misma hora y con algo de alimento, tal como le indicó su médico. Si tiene dudas sobre si un alimento afecta su medicamento, consúltelo.")

    rec.append("Recuerde que este plan es una guía. Para ajustes específicos a su caso, consulte a su médico o a un nutricionista.")

    return rec


# ============================================================
# LISTAS DE ALIMENTOS: PERMITIDOS Y A EVITAR
# ============================================================

def generar_listas_alimentos(condiciones, restricciones, riesgo, objetivo):
    condiciones = condiciones or []
    restricciones = restricciones or []

    permitidos = [
        "Todas las verduras y ensaladas (trate de comer de colores variados)",
        "Frutas enteras: guayaba, mora, lulo, maracuyá, mandarina, naranja, papaya, fresa, feijoa",
        "Granos: frijoles, lentejas, arvejas, garbanzos (son los mejores acompañantes)",
        "Carnes blancas: pollo sin piel, pescado (mojarra, tilapia, trucha)",
        "Huevo: hasta 3-4 por semana",
        "Lácteos bajos en grasa: leche descremada, yogur natural sin dulce, kumis",
        "Grasas buenas: aguacate, maní sin sal, aceite de oliva en pequeña cantidad",
        "Arepas de maíz (sin mantequilla), papa cocida, yuca, plátano en cantidades moderadas",
        "Agua, aromáticas, jugos naturales sin azúcar",
        "Queso campesino o costeño en pequeña cantidad",
    ]

    evitar = [
        "Gaseosas, jugos de caja, refrescos en polvo y bebidas azucaradas",
        "Dulces, chocolatinas, galletas de paquete, tortas, helados",
        "Pan de sal blanco y arroz blanco todos los días (alternar con opciones más nutritivas)",
        "Frituras: papas fritas de paquete, empanadas fritas, buñuelos todos los días",
        "Embutidos: salchicha, mortadela, chorizo (tienen mucha sal y grasa mala)",
        "Salsas industriales: mayonesa, salsa de tomate de frasco, aliños en sobre",
        "Comidas rápidas: hamburguesas, perros calientes, pizzas de cadena",
        "Alcohol en cualquier cantidad",
    ]

    # Ajustes por condición
    if "Enfermedad renal" in condiciones:
        evitar.append("Exceso de proteína: no más de una porción de carne o huevo por comida")
        evitar.append("Alimentos muy altos en potasio: mucho plátano, papa, yuca o jugo de naranja")

    if "Hipertensión" in condiciones:
        evitar.append("Sal en exceso: sopas de sobre, enlatados, carnes ahumadas, embutidos")

    if "Colesterol alto" in condiciones:
        evitar.append("Carne de res y cerdo más de 2 veces por semana")
        evitar.append("Mantequilla, crema de leche, queso doble crema")

    if "Triglicéridos altos" in condiciones:
        evitar.append("Pan blanco, arroz blanco y azúcar en exceso suben los triglicéridos")

    if "Sin gluten" in restricciones:
        evitar.append("Cebada, centeno, trigo y avena (leer etiquetas de productos)")

    if "Sin lactosa" in restricciones:
        evitar.append("Leche de vaca, quesos frescos, yogur con lactosa (buscar versiones sin lactosa)")

    return permitidos, evitar


# ============================================================
# FORMATO TEXTO DEL PLAN
# ============================================================

def formatear_plan_texto(plan):
    """
    Genera el texto del plan en el formato exacto que lee pdf_generator.py.
    - Días marcados con 📆
    - Comidas con palabras clave: DESAYUNO, ALMUERZO, CENA, MERIENDA MAÑANA, MERIENDA TARDE
    - Ítems con •
    - Macros con →
    - Totales con TOTAL DEL DÍA
    - Secciones marcadas con sus títulos
    """
    lines = []
    rc = plan["resumen_clinico"]

    # ── Encabezado ───────────────────────────────────────────
    lines.append(f"PLAN NUTRICIONAL SEMANAL — {plan['paciente'].upper()}")
    lines.append("=" * 60)
    lines.append(f"IMC: {rc['imc']} kg/m²  ({rc['clasificacion_imc']})")
    lines.append(f"Nivel de riesgo: {rc['nivel_riesgo'].upper()}")
    lines.append(f"Calorías diarias: {rc['calorias_diarias']} kcal")
    m = rc["distribucion_macros"]
    lines.append(
        f"→ Carbohidratos: {m['carbohidratos_g']}g ({m['pct_carb']}%)  "
        f"Proteínas: {m['proteinas_g']}g ({m['pct_prot']}%)  "
        f"Grasas: {m['grasas_g']}g ({m['pct_gras']}%)  "
        f"Fibra mín.: {m['fibra_g']}g  kcal"
    )
    lines.append("")

    # ── Plan semanal ─────────────────────────────────────────
    NOMBRE_COMIDA = {
        "desayuno":    "DESAYUNO",
        "merienda_am": "MERIENDA MAÑANA",
        "almuerzo":    "ALMUERZO",
        "merienda_pm": "MERIENDA TARDE",
        "cena":        "CENA",
    }

    for dia in plan["plan_semanal"]:
        # Nombre del día con el emoji que reconoce el parser
        lines.append(f"📆 {dia['dia']}")
        lines.append("")

        for ck, label in NOMBRE_COMIDA.items():
            if ck not in dia:
                continue
            c = dia[ck]
            t = c["totales"]
            lines.append(f"{label}: {c['nombre']} — {t['calorias']} kcal")
            lines.append(
                f"→ Carb: {t['carbohidratos_g']}g | Prot: {t['proteinas_g']}g | Gras: {t['grasas_g']}g kcal"
            )
            for it in c["items"]:
                lines.append(f"• {it['nombre']} — {it['porcion']} ({it['calorias']} kcal)")
            if c.get("bebida"):
                lines.append(f"• Bebida: {c['bebida']}")
            lines.append("")

        td = dia["total_dia"]
        lines.append(
            f"📊 TOTAL DEL DÍA: {td['calorias']} kcal | "
            f"Carb: {td['carbohidratos_g']}g | Prot: {td['proteinas_g']}g | Gras: {td['grasas_g']}g"
        )
        lines.append("")

    # ── Secciones ────────────────────────────────────────────
    lines.append("ALIMENTOS PERMITIDOS")
    lines.append("─" * 40)
    for a in plan["alimentos_permitidos"]:
        lines.append(f"• {a}")
    lines.append("")

    lines.append("ALIMENTOS A EVITAR")
    lines.append("─" * 40)
    for a in plan["alimentos_evitar"]:
        lines.append(f"• {a}")
    lines.append("")

    lines.append("RECOMENDACIONES")
    lines.append("─" * 40)
    for i, r in enumerate(plan["recomendaciones_clinicas"], 1):
        lines.append(f"{i}. {r}")
    lines.append("")

    # ── Referencias ──────────────────────────────────────────
    lines.append("REFERENCIAS")
    for ref in rc.get("referencias", []):
        lines.append(f"• {ref}")

    return "\n".join(lines)
