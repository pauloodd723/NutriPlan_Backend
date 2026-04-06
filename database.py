"""
NUTRIPLAN - Conexión a base de datos
Al iniciar, ejecuta el SQL completo si las tablas no existen.
"""
import os
import pymysql
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def inicializar_base_de_datos():
    """
    Ejecuta nutriplan_db.sql automáticamente al iniciar el backend.
    Usa IF NOT EXISTS en todas las sentencias, así es seguro correrlo
    múltiples veces sin borrar datos existentes.
    """
    # Parsear DATABASE_URL para obtener credenciales
    # Formato: mysql+pymysql://user:password@host/dbname
    try:
        url = DATABASE_URL.replace("mysql+pymysql://", "")
        user_pass, rest    = url.split("@", 1)
        host_db            = rest
        user, password     = user_pass.split(":", 1)
        host, dbname       = host_db.split("/", 1)

        # Leer el archivo SQL
        sql_path = os.path.join(os.path.dirname(__file__), "nutriplan_db.sql")
        if not os.path.exists(sql_path):
            print("⚠️  nutriplan_db.sql no encontrado — saltando inicialización")
            return

        with open(sql_path, "r", encoding="utf-8") as f:
            sql_content = f.read()

        # Conectar directamente con pymysql para ejecutar multi-statement
        conn = pymysql.connect(
            host=host,
            user=user,
            password=password,
            charset="utf8mb4",
            autocommit=True,
        )
        cursor = conn.cursor()

        # Ejecutar sentencia por sentencia (pymysql no soporta multi-statement por defecto)
        statements = [s.strip() for s in sql_content.split(";") if s.strip()]
        errores = 0
        for stmt in statements:
            try:
                cursor.execute(stmt)
            except pymysql.err.OperationalError as e:
                # Ignorar errores de índice duplicado (ya existe)
                if "Duplicate key name" in str(e) or "already exists" in str(e).lower():
                    continue
                print(f"⚠️  SQL warning: {e}")
                errores += 1
            except Exception as e:
                if "already exists" in str(e).lower() or "Duplicate" in str(e):
                    continue
                print(f"⚠️  SQL warning: {e}")

        cursor.close()
        conn.close()

        if errores == 0:
            print("✅ Base de datos inicializada correctamente")
        else:
            print(f"✅ Base de datos lista ({errores} advertencias menores)")

    except Exception as e:
        print(f"❌ Error inicializando base de datos: {e}")
        print("   Verifica DATABASE_URL en el archivo .env")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
