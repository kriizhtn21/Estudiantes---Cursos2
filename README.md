# Sistema de Estudiantes y Cursos

Un sistema web completo desarrollado con Flask y MySQL para gestionar estudiantes y cursos, implementando CRUD completo y relaciones uno a muchos entre las entidades.

## Características

- ✅ **CRUD Completo** para Cursos y Estudiantes
- ✅ **Dashboard** con estadísticas y resumen
- ✅ **Gestión de Cursos** (crear, leer, actualizar, eliminar)
- ✅ **Gestión de Estudiantes** (crear, leer, actualizar, eliminar)
- ✅ **Relación uno a muchos** entre Cursos y Estudiantes
- ✅ **Interfaz web moderna** con Bootstrap 5
- ✅ **Validaciones de formularios** completas
- ✅ **Mensajes de confirmación** y error
- ✅ **Navegación intuitiva** con menús desplegables
- ✅ **Soft Delete** para mantener integridad de datos
- ✅ **API endpoints** para integración
- ✅ **Base de datos MySQL** con triggers y procedimientos

## Requisitos del Sistema

- Python 3.7 o superior
- MySQL 5.7 o superior
- pip (gestor de paquetes de Python)

## Instalación

### 1. Clonar o descargar el proyecto

```bash
# Si tienes git instalado
git clone <url-del-repositorio>
cd estudiantes-cursos

# O simplemente descarga y extrae el archivo ZIP
```

### 2. Crear un entorno virtual (recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar MySQL y la base de datos

1. **Instalar MySQL** (si no lo tienes):
   - Descarga MySQL Server desde [mysql.com](https://dev.mysql.com/downloads/mysql/)
   - O usa XAMPP/WAMP que incluye MySQL

2. **Configurar MySQL Workbench**:
   - Abre MySQL Workbench
   - Conecta a tu servidor MySQL
   - Abre el archivo `mysql_workbench_schema.sql`
   - Ejecuta todo el script (Ctrl+Shift+Enter)

3. **Configurar credenciales**:
   - Edita el archivo `mysql_connection.py`
   - Modifica las credenciales según tu configuración:
   ```python
   DB_CONFIG = {
       'host': 'localhost',
       'port': 3306,
       'user': 'root',
       'password': 'tu_contraseña_aqui',  # Cambia esto
       'database': 'esquema_estudiantes_cursos',
       'charset': 'utf8mb4'
   }
   ```

### 5. Ejecutar la aplicación

```bash
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

**Nota:** La aplicación verificará automáticamente la conexión a MySQL al iniciar.

## Estructura del Proyecto

```
estudiantes-cursos/
├── app.py                          # Aplicación principal Flask con CRUD completo
├── mysql_connection.py             # Configuración y conexión a MySQL
├── mysql_workbench_schema.sql      # Script SQL para MySQL Workbench
├── setup_database.py               # Script de configuración de base de datos
├── requirements.txt                # Dependencias del proyecto
├── README.md                       # Este archivo
└── templates/                      # Plantillas HTML
    ├── base.html                   # Plantilla base con navegación
    ├── dashboard.html              # Dashboard principal
    ├── cursos/                     # Templates para gestión de cursos
    │   ├── lista.html              # Lista de cursos
    │   ├── crear.html              # Formulario crear curso
    │   ├── ver.html                # Ver detalles del curso
    │   └── editar.html             # Formulario editar curso
    └── estudiantes/                # Templates para gestión de estudiantes
        ├── lista.html              # Lista de estudiantes
        ├── crear.html              # Formulario crear estudiante
        ├── ver.html                # Ver detalles del estudiante
        └── editar.html             # Formulario editar estudiante
```

## Funcionalidades Implementadas

### Dashboard Principal (`/`)
- Estadísticas generales del sistema
- Cursos con más estudiantes
- Estudiantes recientes
- Acciones rápidas

### Gestión de Cursos
- **Lista de Cursos** (`/cursos`): Ver todos los cursos con opciones CRUD
- **Crear Curso** (`/cursos/crear`): Formulario para nuevos cursos
- **Ver Curso** (`/cursos/<id>`): Detalles del curso y estudiantes inscritos
- **Editar Curso** (`/cursos/<id>/editar`): Modificar información del curso
- **Eliminar Curso** (`/cursos/<id>/eliminar`): Soft delete con validaciones

### Gestión de Estudiantes
- **Lista de Estudiantes** (`/estudiantes`): Ver todos los estudiantes
- **Crear Estudiante** (`/estudiantes/crear`): Formulario completo con validaciones
- **Ver Estudiante** (`/estudiantes/<id>`): Información detallada del estudiante
- **Editar Estudiante** (`/estudiantes/<id>/editar`): Modificar datos del estudiante
- **Eliminar Estudiante** (`/estudiantes/<id>/eliminar`): Soft delete

### API Endpoints
- `/api/cursos`: Obtener todos los cursos en JSON
- `/api/estudiantes`: Obtener todos los estudiantes en JSON
- `/api/estadisticas`: Estadísticas generales en JSON

## Modelo de Base de Datos

### Tabla: cursos
- `id` (INT, PRIMARY KEY, AUTO_INCREMENT)
- `nombre` (VARCHAR(100), NOT NULL, UNIQUE)
- `descripcion` (TEXT)
- `fecha_creacion` (DATETIME, DEFAULT CURRENT_TIMESTAMP)
- `fecha_actualizacion` (DATETIME, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP)
- `activo` (BOOLEAN, DEFAULT TRUE)

### Tabla: estudiantes
- `id` (INT, PRIMARY KEY, AUTO_INCREMENT)
- `nombre` (VARCHAR(100), NOT NULL)
- `apellido` (VARCHAR(100), NOT NULL)
- `email` (VARCHAR(120), UNIQUE, NOT NULL)
- `telefono` (VARCHAR(20))
- `fecha_nacimiento` (DATE)
- `fecha_inscripcion` (DATETIME, DEFAULT CURRENT_TIMESTAMP)
- `fecha_actualizacion` (DATETIME, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP)
- `curso_id` (INT, FOREIGN KEY -> cursos.id)
- `activo` (BOOLEAN, DEFAULT TRUE)

### Características adicionales de la base de datos:
- **Triggers** para actualización automática de fechas
- **Procedimientos almacenados** para consultas complejas
- **Vistas** para facilitar consultas
- **Índices** para optimizar rendimiento
- **Soft Delete** para mantener integridad referencial

## Relaciones

- **Uno a Muchos**: Un curso puede tener muchos estudiantes, pero un estudiante pertenece a un solo curso
- La relación se establece mediante la clave foránea `curso_id` en la tabla `estudiantes`

## Navegación

- **Dashboard**: Página principal con estadísticas y resumen
- **Cursos**: Menú desplegable con opciones para ver y crear cursos
- **Estudiantes**: Menú desplegable con opciones para ver y crear estudiantes
- **Navegación contextual**: Enlaces entre cursos y estudiantes relacionados

## Tecnologías Utilizadas

- **Backend**: Flask (Python) con SQLAlchemy ORM
- **Base de Datos**: MySQL con triggers y procedimientos almacenados
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Iconos**: Font Awesome 6
- **Validación**: Validaciones del lado servidor y cliente
- **API**: Endpoints REST para integración

## Solución de Problemas

### Error de conexión a MySQL
1. Verifica que MySQL esté ejecutándose
2. Confirma las credenciales en `mysql_connection.py`
3. Asegúrate de que la base de datos `esquema_estudiantes_cursos` existe
4. Ejecuta el script `mysql_workbench_schema.sql` en MySQL Workbench

### Error de dependencias
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Puerto en uso
Si el puerto 5000 está ocupado, modifica la última línea en `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Cambia el puerto
```

### Problemas con la base de datos
1. Verifica que el script SQL se ejecutó correctamente
2. Revisa los logs de MySQL para errores
3. Asegúrate de que el usuario tiene permisos para crear tablas

## Características Técnicas

Este proyecto implementa:
- **CRUD completo** con validaciones del lado servidor
- **Relaciones uno a muchos** entre Cursos y Estudiantes
- **Soft Delete** para mantener integridad de datos
- **Triggers y procedimientos** en MySQL
- **API REST** para integración con otros sistemas
- **Interfaz responsiva** con Bootstrap 5
- **Validaciones** tanto del lado cliente como servidor
- **Manejo de errores** robusto con mensajes informativos

## Archivos Importantes

- **`mysql_workbench_schema.sql`**: Script completo para crear la base de datos
- **`mysql_connection.py`**: Configuración centralizada de conexión
- **`app.py`**: Aplicación Flask con todas las rutas CRUD
- **`templates/`**: Interfaz de usuario completa y moderna

## Licencia

Este proyecto es de uso educativo y de práctica.
