"""
Archivo de conexión a MySQL para el sistema de Estudiantes y Cursos
Configuración centralizada para la conexión a la base de datos
"""

import pymysql
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
import os
from contextlib import contextmanager

# =====================================================
# CONFIGURACIÓN DE CONEXIÓN
# =====================================================

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'emiliateamo',  # Cambia por tu contraseña
    'database': 'esquema_estudiantes_cursos',
    'charset': 'utf8mb4',
    'autocommit': True
}

# URL de conexión para SQLAlchemy
DATABASE_URL = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}?charset={DB_CONFIG['charset']}"

# =====================================================
# CONFIGURACIÓN SQLALCHEMY
# =====================================================

# Crear el motor de base de datos
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False  # Cambiar a True para ver las consultas SQL
)

# Crear la sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# =====================================================
# FUNCIONES DE CONEXIÓN
# =====================================================

def get_db_connection():
    """
    Obtiene una conexión directa a MySQL usando PyMySQL
    Útil para consultas SQL directas
    """
    try:
        connection = pymysql.connect(**DB_CONFIG)
        return connection
    except pymysql.Error as e:
        print(f"Error de conexión a MySQL: {e}")
        raise

def get_db_session():
    """
    Obtiene una sesión de SQLAlchemy
    Útil para operaciones ORM
    """
    try:
        session = SessionLocal()
        return session
    except Exception as e:
        print(f"Error al crear sesión: {e}")
        raise

@contextmanager
def get_db_session_context():
    """
    Context manager para sesiones de base de datos
    Asegura que la sesión se cierre correctamente
    """
    session = get_db_session()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"Error en la sesión: {e}")
        raise
    finally:
        session.close()

# =====================================================
# FUNCIONES DE UTILIDAD
# =====================================================

def test_connection():
    """
    Prueba la conexión a la base de datos
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                print("✅ Conexión a MySQL exitosa")
                return True
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False

def get_database_info():
    """
    Obtiene información de la base de datos
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Información de la base de datos
                cursor.execute("SELECT DATABASE()")
                db_name = cursor.fetchone()[0]
                
                # Versión de MySQL
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()[0]
                
                # Número de tablas
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM information_schema.tables 
                    WHERE table_schema = %s
                """, (db_name,))
                table_count = cursor.fetchone()[0]
                
                return {
                    'database': db_name,
                    'version': version,
                    'tables': table_count
                }
    except Exception as e:
        print(f"Error al obtener información: {e}")
        return None

def execute_raw_sql(query, params=None):
    """
    Ejecuta una consulta SQL directa
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                if query.strip().upper().startswith('SELECT'):
                    return cursor.fetchall()
                else:
                    conn.commit()
                    return cursor.rowcount
    except Exception as e:
        print(f"Error al ejecutar consulta: {e}")
        raise

# =====================================================
# CONFIGURACIÓN PARA FLASK
# =====================================================

def get_flask_db_config():
    """
    Retorna la configuración de base de datos para Flask
    """
    return {
        'SQLALCHEMY_DATABASE_URI': DATABASE_URL,
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SQLALCHEMY_ENGINE_OPTIONS': {
            'pool_pre_ping': True,
            'pool_recycle': 3600,
            'pool_size': 10,
            'max_overflow': 20
        }
    }

# =====================================================
# FUNCIONES DE INICIALIZACIÓN
# =====================================================

def initialize_database():
    """
    Inicializa la base de datos creando las tablas si no existen
    """
    try:
        # Verificar conexión
        if not test_connection():
            return False
        
        # Obtener información
        info = get_database_info()
        if info:
            print(f"📊 Base de datos: {info['database']}")
            print(f"🔧 Versión MySQL: {info['version']}")
            print(f"📋 Tablas: {info['tables']}")
        
        return True
    except Exception as e:
        print(f"Error al inicializar base de datos: {e}")
        return False

# =====================================================
# CONSULTAS PREDEFINIDAS
# =====================================================

def get_estudiantes_con_cursos():
    """
    Obtiene todos los estudiantes con información de sus cursos
    """
    query = """
    SELECT 
        e.id,
        e.nombre,
        e.apellido,
        e.email,
        e.telefono,
        e.fecha_nacimiento,
        e.fecha_inscripcion,
        c.nombre AS curso_nombre,
        c.descripcion AS curso_descripcion
    FROM estudiantes e
    INNER JOIN cursos c ON e.curso_id = c.id
    WHERE e.activo = TRUE
    ORDER BY e.apellido, e.nombre
    """
    return execute_raw_sql(query)

def get_cursos_con_estadisticas():
    """
    Obtiene todos los cursos con estadísticas de estudiantes
    """
    query = """
    SELECT 
        c.id,
        c.nombre,
        c.descripcion,
        c.fecha_creacion,
        COUNT(e.id) AS total_estudiantes,
        COUNT(CASE WHEN e.fecha_inscripcion >= DATE_SUB(NOW(), INTERVAL 30 DAY) THEN 1 END) AS estudiantes_mes
    FROM cursos c
    LEFT JOIN estudiantes e ON c.id = e.curso_id AND e.activo = TRUE
    WHERE c.activo = TRUE
    GROUP BY c.id, c.nombre, c.descripcion, c.fecha_creacion
    ORDER BY total_estudiantes DESC
    """
    return execute_raw_sql(query)

# =====================================================
# PRUEBA DE CONEXIÓN
# =====================================================

if __name__ == "__main__":
    print("🔧 Probando conexión a MySQL...")
    
    if test_connection():
        print("✅ Conexión exitosa")
        
        # Inicializar base de datos
        if initialize_database():
            print("✅ Base de datos inicializada correctamente")
            
            # Probar consultas
            print("\n📊 Probando consultas...")
            
            try:
                estudiantes = get_estudiantes_con_cursos()
                print(f"✅ Estudiantes encontrados: {len(estudiantes)}")
                
                cursos = get_cursos_con_estadisticas()
                print(f"✅ Cursos encontrados: {len(cursos)}")
                
            except Exception as e:
                print(f"❌ Error en consultas: {e}")
        else:
            print("❌ Error al inicializar base de datos")
    else:
        print("❌ No se pudo conectar a MySQL")
        print("\n💡 Verifica que:")
        print("1. MySQL esté ejecutándose")
        print("2. Las credenciales sean correctas")
        print("3. La base de datos 'esquema_estudiantes_cursos' exista")
        print("4. El usuario tenga permisos necesarios")
