"""
NUTRIPLAN - Utilidades de autenticación
JWT, bcrypt, dependencias de usuario actual
"""
import bcrypt
import secrets
import string
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import text
from jose import JWTError, jwt

from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def generate_access_token(length: int = 40) -> str:
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    print(f"🔑 TOKEN: {token[:20] if token else 'VACIO'}")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No autorizado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print(f"✅ PAYLOAD: {payload}")
        user_id = payload.get("sub")
        if user_id is None:
            print("❌ user_id es None")
            raise credentials_exception
        user_id = int(user_id)
    except (JWTError, ValueError) as e:
        print(f"❌ JWT ERROR: {e}")
        raise credentials_exception

    user = db.execute(text("""
        SELECT u.id, u.username, r.nombre as rol, u.institucion_id, u.activo
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.id
        WHERE u.id = :uid
    """), {"uid": user_id}).fetchone()

    print(f"👤 USUARIO DB: {user}")

    if user is None or not user.activo:
        print("❌ Usuario no encontrado o inactivo")
        raise credentials_exception
    return user


def require_role(*roles):
    def checker(current_user=Depends(get_current_user)):
        if current_user.rol not in roles:
            raise HTTPException(status_code=403, detail="Sin permisos suficientes")
        return current_user
    return checker
