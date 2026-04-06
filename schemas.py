"""
NUTRIPLAN - Modelos Pydantic (schemas)
"""
from pydantic import BaseModel
from typing import Optional, List


class TokenRequest(BaseModel):
    token: str

class ValidarTokenResponse(BaseModel):
    valido: bool
    institucion_id: Optional[int] = None

class CreateUserWithToken(BaseModel):
    token: str
    username: str
    password: str
    terminos_aceptados: bool   # obligatorio

class CreateDirectivoRequest(BaseModel):
    username: str
    password: str
    rol_interno: str = "doctor"

class TokenGenerarRequest(BaseModel):
    institucion_id: Optional[int] = None
    dias_expiracion: int = 30

class InstitucionCreate(BaseModel):
    nombre: str
    nit: Optional[str] = None
    ciudad: Optional[str] = None

class PacienteCreate(BaseModel):
    identificacion: Optional[str] = None
    email: Optional[str] = None
    nombre: str
    edad: int
    sexo_biologico: str
    peso_kg: float
    estatura_cm: float
    nivel_actividad: str
    objetivo_principal: str
    comidas_por_dia: int = 5
    glucosa_ayunas: Optional[float] = None
    hba1c: Optional[float] = None
    medicamentos: Optional[str] = None
    condiciones: Optional[List[str]] = []
    tipo_alimentacion: Optional[str] = None
    restricciones: Optional[List[str]] = []
    presupuesto: Optional[str] = "moderado"
    notas_adicionales: Optional[str] = None
    alimentos_favoritos: Optional[str] = None

class PacienteUpdate(BaseModel):
    identificacion: Optional[str] = None
    email: Optional[str] = None
    nombre: Optional[str] = None
    edad: Optional[int] = None
    peso_kg: Optional[float] = None
    estatura_cm: Optional[float] = None
    nivel_actividad: Optional[str] = None
    objetivo_principal: Optional[str] = None
    glucosa_ayunas: Optional[float] = None
    hba1c: Optional[float] = None
    medicamentos: Optional[str] = None

class PerfilUpdate(BaseModel):
    nombre_display: Optional[str] = None
    email: Optional[str] = None
    identificacion: Optional[str] = None

class FirmaUpdate(BaseModel):
    firma_imagen: str              # base64 PNG
    terminos_aceptados: bool       # debe ser True

class TerminosUpdate(BaseModel):
    terminos_aceptados: bool
