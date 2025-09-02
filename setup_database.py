#!/usr/bin/env python3
"""
Script para configurar la base de datos MySQL
Ejecuta este script antes de usar la aplicación Flask
"""

import pymysql
import sys

def setup_database():
    print("🔧 Configurando base de datos MySQL...")
    
    # Configuración de conexión - MODIFICA ESTOS VALORES
    config = {
        'host': 'localhost',
        'user': 'root',  # Cambia por tu usuario de MySQL
        'password': 'emiliateamo',  # Cambia por tu contraseña de MySQL (deja vacío si no tienes)
        'charset': 'utf8mb4'
    }
    
    try:
        # Conectar a MySQL
        print("📡 Conectando a MySQL...")
        connection = pymysql.connect(**config)
        cursor = connection.cursor()
        
        # Crear la base de datos
        print("🗄️ Creando base de datos 'esquema_estudiantes_cursos'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS esquema_estudiantes_cursos")
        
        # Usar la base de datos
        cursor.execute("USE esquema_estudiantes_cursos")
        
        # Crear tabla de cursos
        print("📚 Creando tabla 'cursos'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cursos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                descripcion TEXT,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Crear tabla de estudiantes
        print("👥 Creando tabla 'estudiantes'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                apellido VARCHAR(100) NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                fecha_inscripcion DATETIME DEFAULT CURRENT_TIMESTAMP,
                curso_id INT NOT NULL,
                FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE
            )
        """)
        
        # Insertar datos de ejemplo
        print("📝 Insertando datos de ejemplo...")
        cursos_ejemplo = [
            ('Programación Web', 'Curso completo de desarrollo web con HTML, CSS, JavaScript y frameworks modernos'),
            ('Base de Datos', 'Fundamentos de bases de datos relacionales y SQL'),
            ('Python Avanzado', 'Programación avanzada en Python con frameworks como Django y Flask'),
            ('Desarrollo Móvil', 'Desarrollo de aplicaciones móviles nativas e híbridas')
        ]
        
        for curso in cursos_ejemplo:
            cursor.execute("INSERT IGNORE INTO cursos (nombre, descripcion) VALUES (%s, %s)", curso)
        
        estudiantes_ejemplo = [
            ('Juan', 'Pérez', 'juan.perez@email.com', 1),
            ('María', 'González', 'maria.gonzalez@email.com', 1),
            ('Carlos', 'López', 'carlos.lopez@email.com', 2),
            ('Ana', 'Martínez', 'ana.martinez@email.com', 3),
            ('Luis', 'Rodríguez', 'luis.rodriguez@email.com', 4)
        ]
        
        for estudiante in estudiantes_ejemplo:
            cursor.execute("INSERT IGNORE INTO estudiantes (nombre, apellido, email, curso_id) VALUES (%s, %s, %s, %s)", estudiante)
        
        # Confirmar cambios
        connection.commit()
        
        print("✅ ¡Base de datos configurada exitosamente!")
        print("🚀 Ahora puedes ejecutar: python app.py")
        
    except pymysql.Error as e:
        print(f"❌ Error de MySQL: {e}")
        print("\n💡 Posibles soluciones:")
        print("1. Verifica que MySQL esté ejecutándose")
        print("2. Modifica las credenciales en este script")
        print("3. Asegúrate de que el usuario tenga permisos para crear bases de datos")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        sys.exit(1)
        
    finally:
        if 'connection' in locals():
            connection.close()

if __name__ == "__main__":
    setup_database()

