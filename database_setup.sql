-- Script SQL para crear la base de datos y tablas
-- Ejecutar este script en MySQL antes de usar la aplicación

-- Crear la base de datos
CREATE DATABASE IF NOT EXISTS esquema_estudiantes_cursos;
USE esquema_estudiantes_cursos;

-- Crear tabla de cursos
CREATE TABLE IF NOT EXISTS cursos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Crear tabla de estudiantes
CREATE TABLE IF NOT EXISTS estudiantes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    fecha_inscripcion DATETIME DEFAULT CURRENT_TIMESTAMP,
    curso_id INT NOT NULL,
    FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE
);

-- Insertar algunos datos de ejemplo (opcional)
INSERT INTO cursos (nombre, descripcion) VALUES
('Programación Web', 'Curso completo de desarrollo web con HTML, CSS, JavaScript y frameworks modernos'),
('Base de Datos', 'Fundamentos de bases de datos relacionales y SQL'),
('Python Avanzado', 'Programación avanzada en Python con frameworks como Django y Flask'),
('Desarrollo Móvil', 'Desarrollo de aplicaciones móviles nativas e híbridas');

-- Insertar algunos estudiantes de ejemplo (opcional)
INSERT INTO estudiantes (nombre, apellido, email, curso_id) VALUES
('Juan', 'Pérez', 'juan.perez@email.com', 1),
('María', 'González', 'maria.gonzalez@email.com', 1),
('Carlos', 'López', 'carlos.lopez@email.com', 2),
('Ana', 'Martínez', 'ana.martinez@email.com', 3),
('Luis', 'Rodríguez', 'luis.rodriguez@email.com', 4);

-- Verificar que las tablas se crearon correctamente
SHOW TABLES;
DESCRIBE cursos;
DESCRIBE estudiantes;
