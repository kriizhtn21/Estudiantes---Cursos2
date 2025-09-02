-- =====================================================
-- SCRIPT PARA MYSQL WORKBENCH
-- Sistema de Estudiantes y Cursos con CRUD Completo
-- =====================================================

-- Eliminar base de datos si existe (opcional)
-- DROP DATABASE IF EXISTS esquema_estudiantes_cursos;

-- Crear la base de datos
CREATE DATABASE IF NOT EXISTS esquema_estudiantes_cursos
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

-- Usar la base de datos
USE esquema_estudiantes_cursos;

-- =====================================================
-- TABLA: CURSOS
-- =====================================================
CREATE TABLE IF NOT EXISTS cursos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    INDEX idx_nombre (nombre),
    INDEX idx_activo (activo)
) ENGINE=InnoDB;

-- =====================================================
-- TABLA: ESTUDIANTES
-- =====================================================
CREATE TABLE IF NOT EXISTS estudiantes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    telefono VARCHAR(20),
    fecha_nacimiento DATE,
    fecha_inscripcion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    curso_id INT NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX idx_email (email),
    INDEX idx_curso (curso_id),
    INDEX idx_activo (activo),
    INDEX idx_nombre_apellido (nombre, apellido)
) ENGINE=InnoDB;

-- =====================================================
-- DATOS DE EJEMPLO
-- =====================================================

-- Insertar cursos de ejemplo
INSERT INTO cursos (nombre, descripcion) VALUES
('Programación Web', 'Curso completo de desarrollo web con HTML, CSS, JavaScript, React y Node.js. Aprende a crear aplicaciones web modernas y responsivas.'),
('Base de Datos', 'Fundamentos de bases de datos relacionales, SQL, diseño de esquemas y optimización de consultas.'),
('Python Avanzado', 'Programación avanzada en Python con frameworks como Django, Flask, FastAPI y desarrollo de APIs.'),
('Desarrollo Móvil', 'Desarrollo de aplicaciones móviles nativas e híbridas con React Native y Flutter.'),
('Machine Learning', 'Introducción al aprendizaje automático con Python, scikit-learn y TensorFlow.'),
('DevOps', 'Automatización, contenedores con Docker, CI/CD y despliegue en la nube.');

-- Insertar estudiantes de ejemplo
INSERT INTO estudiantes (nombre, apellido, email, telefono, fecha_nacimiento, curso_id) VALUES
('Juan', 'Pérez', 'juan.perez@email.com', '+34 600 123 456', '1995-03-15', 1),
('María', 'González', 'maria.gonzalez@email.com', '+34 600 234 567', '1998-07-22', 1),
('Carlos', 'López', 'carlos.lopez@email.com', '+34 600 345 678', '1993-11-08', 2),
('Ana', 'Martínez', 'ana.martinez@email.com', '+34 600 456 789', '1996-05-14', 3),
('Luis', 'Rodríguez', 'luis.rodriguez@email.com', '+34 600 567 890', '1994-09-30', 4),
('Laura', 'Fernández', 'laura.fernandez@email.com', '+34 600 678 901', '1997-12-03', 1),
('Pedro', 'Sánchez', 'pedro.sanchez@email.com', '+34 600 789 012', '1992-01-18', 2),
('Carmen', 'Ruiz', 'carmen.ruiz@email.com', '+34 600 890 123', '1999-04-25', 3),
('David', 'Herrera', 'david.herrera@email.com', '+34 600 901 234', '1991-08-12', 4),
('Isabel', 'Jiménez', 'isabel.jimenez@email.com', '+34 600 012 345', '1996-06-07', 5);

-- =====================================================
-- VISTAS ÚTILES
-- =====================================================

-- Vista: Estudiantes con información del curso
CREATE OR REPLACE VIEW vista_estudiantes_cursos AS
SELECT 
    e.id,
    e.nombre,
    e.apellido,
    e.email,
    e.telefono,
    e.fecha_nacimiento,
    e.fecha_inscripcion,
    c.nombre AS curso_nombre,
    c.descripcion AS curso_descripcion,
    e.activo
FROM estudiantes e
INNER JOIN cursos c ON e.curso_id = c.id
WHERE e.activo = TRUE;

-- Vista: Estadísticas de cursos
CREATE OR REPLACE VIEW vista_estadisticas_cursos AS
SELECT 
    c.id,
    c.nombre,
    c.descripcion,
    COUNT(e.id) AS total_estudiantes,
    COUNT(CASE WHEN e.fecha_inscripcion >= DATE_SUB(NOW(), INTERVAL 30 DAY) THEN 1 END) AS estudiantes_mes,
    c.fecha_creacion,
    c.activo
FROM cursos c
LEFT JOIN estudiantes e ON c.id = e.curso_id AND e.activo = TRUE
GROUP BY c.id, c.nombre, c.descripcion, c.fecha_creacion, c.activo;

-- =====================================================
-- PROCEDIMIENTOS ALMACENADOS
-- =====================================================

-- Procedimiento: Obtener estudiantes por curso
DELIMITER //
CREATE PROCEDURE ObtenerEstudiantesPorCurso(IN curso_id_param INT)
BEGIN
    SELECT 
        e.id,
        e.nombre,
        e.apellido,
        e.email,
        e.telefono,
        e.fecha_nacimiento,
        e.fecha_inscripcion,
        c.nombre AS curso_nombre
    FROM estudiantes e
    INNER JOIN cursos c ON e.curso_id = c.id
    WHERE e.curso_id = curso_id_param AND e.activo = TRUE
    ORDER BY e.apellido, e.nombre;
END //
DELIMITER ;

-- Procedimiento: Estadísticas generales
DELIMITER //
CREATE PROCEDURE ObtenerEstadisticasGenerales()
BEGIN
    SELECT 
        (SELECT COUNT(*) FROM cursos WHERE activo = TRUE) AS total_cursos,
        (SELECT COUNT(*) FROM estudiantes WHERE activo = TRUE) AS total_estudiantes,
        (SELECT COUNT(*) FROM estudiantes WHERE fecha_inscripcion >= DATE_SUB(NOW(), INTERVAL 30 DAY)) AS estudiantes_mes,
        (SELECT AVG(estudiantes_por_curso) FROM (
            SELECT COUNT(*) as estudiantes_por_curso 
            FROM estudiantes 
            WHERE activo = TRUE 
            GROUP BY curso_id
        ) AS subquery) AS promedio_estudiantes_por_curso;
END //
DELIMITER ;

-- =====================================================
-- TRIGGERS
-- =====================================================

-- Trigger: Actualizar fecha_actualizacion en cursos
DELIMITER //
CREATE TRIGGER tr_cursos_actualizacion
    BEFORE UPDATE ON cursos
    FOR EACH ROW
BEGIN
    SET NEW.fecha_actualizacion = CURRENT_TIMESTAMP;
END //
DELIMITER ;

-- Trigger: Actualizar fecha_actualizacion en estudiantes
DELIMITER //
CREATE TRIGGER tr_estudiantes_actualizacion
    BEFORE UPDATE ON estudiantes
    FOR EACH ROW
BEGIN
    SET NEW.fecha_actualizacion = CURRENT_TIMESTAMP;
END //
DELIMITER ;

-- =====================================================
-- CONSULTAS DE VERIFICACIÓN
-- =====================================================

-- Verificar que las tablas se crearon correctamente
SHOW TABLES;

-- Ver estructura de las tablas
DESCRIBE cursos;
DESCRIBE estudiantes;

-- Ver datos insertados
SELECT 'CURSOS:' as tabla;
SELECT * FROM cursos;

SELECT 'ESTUDIANTES:' as tabla;
SELECT * FROM vista_estudiantes_cursos;

-- Ver estadísticas
SELECT 'ESTADÍSTICAS:' as tabla;
CALL ObtenerEstadisticasGenerales();

-- =====================================================
-- INSTRUCCIONES DE USO
-- =====================================================

/*
INSTRUCCIONES PARA MYSQL WORKBENCH:

1. Abrir MySQL Workbench
2. Conectar a tu servidor MySQL
3. Abrir este archivo (mysql_workbench_schema.sql)
4. Ejecutar todo el script (Ctrl+Shift+Enter)
5. Verificar que se creó la base de datos 'esquema_estudiantes_cursos'
6. Verificar que se insertaron los datos de ejemplo

CONSULTAS ÚTILES:

-- Ver todos los estudiantes con sus cursos:
SELECT * FROM vista_estudiantes_cursos;

-- Ver estadísticas de cursos:
SELECT * FROM vista_estadisticas_cursos;

-- Obtener estudiantes de un curso específico:
CALL ObtenerEstudiantesPorCurso(1);

-- Ver estadísticas generales:
CALL ObtenerEstadisticasGenerales();

-- Buscar estudiantes por nombre:
SELECT * FROM vista_estudiantes_cursos 
WHERE nombre LIKE '%Juan%' OR apellido LIKE '%Pérez%';

-- Ver cursos con más estudiantes:
SELECT * FROM vista_estadisticas_cursos 
ORDER BY total_estudiantes DESC;
*/
