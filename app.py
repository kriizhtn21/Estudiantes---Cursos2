from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
import os
from mysql_connection import get_flask_db_config, test_connection

app = Flask(__name__)

# Configuración de la base de datos usando el archivo de conexión
db_config = get_flask_db_config()
app.config.update(db_config)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'

db = SQLAlchemy(app)

# Modelos
class Curso(db.Model):
    __tablename__ = 'cursos'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.Text)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relación uno a muchos con estudiantes
    estudiantes = db.relationship('Estudiante', backref='curso', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Curso {self.nombre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'fecha_creacion': self.fecha_creacion.strftime('%d/%m/%Y %H:%M'),
            'fecha_actualizacion': self.fecha_actualizacion.strftime('%d/%m/%Y %H:%M'),
            'activo': self.activo,
            'total_estudiantes': len(self.estudiantes)
        }

class Estudiante(db.Model):
    __tablename__ = 'estudiantes'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    fecha_nacimiento = db.Column(db.Date)
    fecha_inscripcion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    activo = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Estudiante {self.nombre} {self.apellido}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'email': self.email,
            'telefono': self.telefono,
            'fecha_nacimiento': self.fecha_nacimiento.strftime('%d/%m/%Y') if self.fecha_nacimiento else None,
            'fecha_inscripcion': self.fecha_inscripcion.strftime('%d/%m/%Y %H:%M'),
            'fecha_actualizacion': self.fecha_actualizacion.strftime('%d/%m/%Y %H:%M'),
            'curso_id': self.curso_id,
            'curso_nombre': self.curso.nombre if self.curso else None,
            'activo': self.activo
        }

# =====================================================
# RUTAS PRINCIPALES
# =====================================================

@app.route('/')
def index():
    """Página principal - Dashboard con estadísticas"""
    try:
        # Estadísticas generales
        total_cursos = Curso.query.filter_by(activo=True).count()
        total_estudiantes = Estudiante.query.filter_by(activo=True).count()
        
        # Cursos con más estudiantes
        cursos_populares = db.session.query(
            Curso.nombre,
            db.func.count(Estudiante.id).label('total_estudiantes')
        ).join(Estudiante).filter(
            Curso.activo == True,
            Estudiante.activo == True
        ).group_by(Curso.id).order_by(
            db.func.count(Estudiante.id).desc()
        ).limit(5).all()
        
        # Estudiantes recientes
        estudiantes_recientes = Estudiante.query.filter_by(activo=True).order_by(
            Estudiante.fecha_inscripcion.desc()
        ).limit(5).all()
        
        return render_template('dashboard.html', 
                             total_cursos=total_cursos,
                             total_estudiantes=total_estudiantes,
                             cursos_populares=cursos_populares,
                             estudiantes_recientes=estudiantes_recientes)
    except Exception as e:
        flash(f'Error al cargar el dashboard: {str(e)}', 'error')
        return redirect(url_for('cursos'))

# =====================================================
# CRUD CURSOS
# =====================================================

@app.route('/cursos')
def cursos():
    """Lista todos los cursos"""
    try:
        cursos = Curso.query.filter_by(activo=True).order_by(Curso.nombre).all()
        return render_template('cursos/lista.html', cursos=cursos)
    except Exception as e:
        flash(f'Error al cargar cursos: {str(e)}', 'error')
        return render_template('cursos/lista.html', cursos=[])

@app.route('/cursos/crear')
def crear_curso_form():
    """Formulario para crear un nuevo curso"""
    return render_template('cursos/crear.html')

@app.route('/cursos/crear', methods=['POST'])
def crear_curso():
    """Crea un nuevo curso"""
    try:
        nombre = request.form.get('nombre', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        
        if not nombre:
            flash('El nombre del curso es obligatorio', 'error')
            return redirect(url_for('crear_curso_form'))
        
        # Verificar si el curso ya existe
        curso_existente = Curso.query.filter_by(nombre=nombre, activo=True).first()
        if curso_existente:
            flash('Ya existe un curso con ese nombre', 'error')
            return redirect(url_for('crear_curso_form'))
        
        nuevo_curso = Curso(nombre=nombre, descripcion=descripcion)
        db.session.add(nuevo_curso)
        db.session.commit()
        
        flash('Curso creado exitosamente', 'success')
        return redirect(url_for('ver_curso', curso_id=nuevo_curso.id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al crear curso: {str(e)}', 'error')
        return redirect(url_for('crear_curso_form'))

@app.route('/cursos/<int:curso_id>')
def ver_curso(curso_id):
    """Muestra un curso específico y sus estudiantes"""
    try:
        curso = Curso.query.get_or_404(curso_id)
        estudiantes = Estudiante.query.filter_by(curso_id=curso_id, activo=True).order_by(
            Estudiante.apellido, Estudiante.nombre
        ).all()
        return render_template('cursos/ver.html', curso=curso, estudiantes=estudiantes)
    except Exception as e:
        flash(f'Error al cargar el curso: {str(e)}', 'error')
        return redirect(url_for('cursos'))

@app.route('/cursos/<int:curso_id>/editar')
def editar_curso_form(curso_id):
    """Formulario para editar un curso"""
    try:
        curso = Curso.query.get_or_404(curso_id)
        return render_template('cursos/editar.html', curso=curso)
    except Exception as e:
        flash(f'Error al cargar el curso: {str(e)}', 'error')
        return redirect(url_for('cursos'))

@app.route('/cursos/<int:curso_id>/editar', methods=['POST'])
def editar_curso(curso_id):
    """Actualiza un curso"""
    try:
        curso = Curso.query.get_or_404(curso_id)
        
        nombre = request.form.get('nombre', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        
        if not nombre:
            flash('El nombre del curso es obligatorio', 'error')
            return redirect(url_for('editar_curso_form', curso_id=curso_id))
        
        # Verificar si el nombre ya existe en otro curso
        curso_existente = Curso.query.filter(
            Curso.nombre == nombre,
            Curso.id != curso_id,
            Curso.activo == True
        ).first()
        
        if curso_existente:
            flash('Ya existe otro curso con ese nombre', 'error')
            return redirect(url_for('editar_curso_form', curso_id=curso_id))
        
        curso.nombre = nombre
        curso.descripcion = descripcion
        db.session.commit()
        
        flash('Curso actualizado exitosamente', 'success')
        return redirect(url_for('ver_curso', curso_id=curso_id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al actualizar curso: {str(e)}', 'error')
        return redirect(url_for('editar_curso_form', curso_id=curso_id))

@app.route('/cursos/<int:curso_id>/eliminar', methods=['POST'])
def eliminar_curso(curso_id):
    """Elimina un curso (soft delete)"""
    try:
        curso = Curso.query.get_or_404(curso_id)
        
        # Verificar si tiene estudiantes
        estudiantes_count = Estudiante.query.filter_by(curso_id=curso_id, activo=True).count()
        if estudiantes_count > 0:
            flash(f'No se puede eliminar el curso porque tiene {estudiantes_count} estudiante(s) inscrito(s)', 'error')
            return redirect(url_for('ver_curso', curso_id=curso_id))
        
        curso.activo = False
        db.session.commit()
        
        flash('Curso eliminado exitosamente', 'success')
        return redirect(url_for('cursos'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar curso: {str(e)}', 'error')
        return redirect(url_for('ver_curso', curso_id=curso_id))

# =====================================================
# CRUD ESTUDIANTES
# =====================================================

@app.route('/estudiantes')
def estudiantes():
    """Lista todos los estudiantes"""
    try:
        estudiantes = Estudiante.query.filter_by(activo=True).order_by(
            Estudiante.apellido, Estudiante.nombre
        ).all()
        return render_template('estudiantes/lista.html', estudiantes=estudiantes)
    except Exception as e:
        flash(f'Error al cargar estudiantes: {str(e)}', 'error')
        return render_template('estudiantes/lista.html', estudiantes=[])

@app.route('/estudiantes/crear')
def crear_estudiante_form():
    """Formulario para crear un nuevo estudiante"""
    try:
        cursos = Curso.query.filter_by(activo=True).order_by(Curso.nombre).all()
        return render_template('estudiantes/crear.html', cursos=cursos)
    except Exception as e:
        flash(f'Error al cargar cursos: {str(e)}', 'error')
        return redirect(url_for('estudiantes'))

@app.route('/estudiantes/crear', methods=['POST'])
def crear_estudiante():
    """Crea un nuevo estudiante"""
    try:
        nombre = request.form.get('nombre', '').strip()
        apellido = request.form.get('apellido', '').strip()
        email = request.form.get('email', '').strip()
        telefono = request.form.get('telefono', '').strip()
        fecha_nacimiento_str = request.form.get('fecha_nacimiento', '')
        curso_id = request.form.get('curso_id')
        
        # Validaciones
        if not all([nombre, apellido, email, curso_id]):
            flash('Los campos nombre, apellido, email y curso son obligatorios', 'error')
            return redirect(url_for('crear_estudiante_form'))
        
        # Verificar si el email ya existe
        estudiante_existente = Estudiante.query.filter_by(email=email, activo=True).first()
        if estudiante_existente:
            flash('Ya existe un estudiante con este email', 'error')
            return redirect(url_for('crear_estudiante_form'))
        
        # Verificar que el curso existe
        curso = Curso.query.filter_by(id=curso_id, activo=True).first()
        if not curso:
            flash('El curso seleccionado no es válido', 'error')
            return redirect(url_for('crear_estudiante_form'))
        
        # Procesar fecha de nacimiento
        fecha_nacimiento = None
        if fecha_nacimiento_str:
            try:
                fecha_nacimiento = datetime.strptime(fecha_nacimiento_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Formato de fecha de nacimiento inválido', 'error')
                return redirect(url_for('crear_estudiante_form'))
        
        nuevo_estudiante = Estudiante(
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono,
            fecha_nacimiento=fecha_nacimiento,
            curso_id=curso_id
        )
        
        db.session.add(nuevo_estudiante)
        db.session.commit()
        
        flash('Estudiante creado exitosamente', 'success')
        return redirect(url_for('ver_estudiante', estudiante_id=nuevo_estudiante.id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al crear estudiante: {str(e)}', 'error')
        return redirect(url_for('crear_estudiante_form'))

@app.route('/estudiantes/<int:estudiante_id>')
def ver_estudiante(estudiante_id):
    """Muestra un estudiante específico"""
    try:
        estudiante = Estudiante.query.get_or_404(estudiante_id)
        return render_template('estudiantes/ver.html', estudiante=estudiante)
    except Exception as e:
        flash(f'Error al cargar el estudiante: {str(e)}', 'error')
        return redirect(url_for('estudiantes'))

@app.route('/estudiantes/<int:estudiante_id>/editar')
def editar_estudiante_form(estudiante_id):
    """Formulario para editar un estudiante"""
    try:
        estudiante = Estudiante.query.get_or_404(estudiante_id)
        cursos = Curso.query.filter_by(activo=True).order_by(Curso.nombre).all()
        return render_template('estudiantes/editar.html', estudiante=estudiante, cursos=cursos)
    except Exception as e:
        flash(f'Error al cargar el estudiante: {str(e)}', 'error')
        return redirect(url_for('estudiantes'))

@app.route('/estudiantes/<int:estudiante_id>/editar', methods=['POST'])
def editar_estudiante(estudiante_id):
    """Actualiza un estudiante"""
    try:
        estudiante = Estudiante.query.get_or_404(estudiante_id)
        
        nombre = request.form.get('nombre', '').strip()
        apellido = request.form.get('apellido', '').strip()
        email = request.form.get('email', '').strip()
        telefono = request.form.get('telefono', '').strip()
        fecha_nacimiento_str = request.form.get('fecha_nacimiento', '')
        curso_id = request.form.get('curso_id')
        
        # Validaciones
        if not all([nombre, apellido, email, curso_id]):
            flash('Los campos nombre, apellido, email y curso son obligatorios', 'error')
            return redirect(url_for('editar_estudiante_form', estudiante_id=estudiante_id))
        
        # Verificar si el email ya existe en otro estudiante
        estudiante_existente = Estudiante.query.filter(
            Estudiante.email == email,
            Estudiante.id != estudiante_id,
            Estudiante.activo == True
        ).first()
        
        if estudiante_existente:
            flash('Ya existe otro estudiante con este email', 'error')
            return redirect(url_for('editar_estudiante_form', estudiante_id=estudiante_id))
        
        # Verificar que el curso existe
        curso = Curso.query.filter_by(id=curso_id, activo=True).first()
        if not curso:
            flash('El curso seleccionado no es válido', 'error')
            return redirect(url_for('editar_estudiante_form', estudiante_id=estudiante_id))
        
        # Procesar fecha de nacimiento
        fecha_nacimiento = None
        if fecha_nacimiento_str:
            try:
                fecha_nacimiento = datetime.strptime(fecha_nacimiento_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Formato de fecha de nacimiento inválido', 'error')
                return redirect(url_for('editar_estudiante_form', estudiante_id=estudiante_id))
        
        estudiante.nombre = nombre
        estudiante.apellido = apellido
        estudiante.email = email
        estudiante.telefono = telefono
        estudiante.fecha_nacimiento = fecha_nacimiento
        estudiante.curso_id = curso_id
        
        db.session.commit()
        
        flash('Estudiante actualizado exitosamente', 'success')
        return redirect(url_for('ver_estudiante', estudiante_id=estudiante_id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al actualizar estudiante: {str(e)}', 'error')
        return redirect(url_for('editar_estudiante_form', estudiante_id=estudiante_id))

@app.route('/estudiantes/<int:estudiante_id>/eliminar', methods=['POST'])
def eliminar_estudiante(estudiante_id):
    """Elimina un estudiante (soft delete)"""
    try:
        estudiante = Estudiante.query.get_or_404(estudiante_id)
        curso_id = estudiante.curso_id
        
        estudiante.activo = False
        db.session.commit()
        
        flash('Estudiante eliminado exitosamente', 'success')
        return redirect(url_for('ver_curso', curso_id=curso_id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar estudiante: {str(e)}', 'error')
        return redirect(url_for('ver_estudiante', estudiante_id=estudiante_id))

# =====================================================
# API ENDPOINTS (OPCIONAL)
# =====================================================

@app.route('/api/cursos')
def api_cursos():
    """API endpoint para obtener todos los cursos"""
    try:
        cursos = Curso.query.filter_by(activo=True).all()
        return jsonify([curso.to_dict() for curso in cursos])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/estudiantes')
def api_estudiantes():
    """API endpoint para obtener todos los estudiantes"""
    try:
        estudiantes = Estudiante.query.filter_by(activo=True).all()
        return jsonify([estudiante.to_dict() for estudiante in estudiantes])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/estadisticas')
def api_estadisticas():
    """API endpoint para obtener estadísticas"""
    try:
        total_cursos = Curso.query.filter_by(activo=True).count()
        total_estudiantes = Estudiante.query.filter_by(activo=True).count()
        
        return jsonify({
            'total_cursos': total_cursos,
            'total_estudiantes': total_estudiantes
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =====================================================
# INICIALIZACIÓN DE LA APLICACIÓN
# =====================================================

if __name__ == '__main__':
    # Verificar conexión a MySQL
    print("🔧 Verificando conexión a MySQL...")
    if not test_connection():
        print("❌ No se pudo conectar a MySQL")
        print("💡 Asegúrate de que:")
        print("1. MySQL esté ejecutándose")
        print("2. Las credenciales en mysql_connection.py sean correctas")
        print("3. La base de datos 'esquema_estudiantes_cursos' exista")
        print("4. Ejecutes el script mysql_workbench_schema.sql en MySQL Workbench")
        exit(1)
    
    print("✅ Conexión a MySQL exitosa")
    
    with app.app_context():
        try:
            # Crear las tablas si no existen
            print("📋 Creando tablas...")
            db.create_all()
            print("✅ Tablas creadas/verificadas correctamente")
            
            # Verificar si hay datos
            cursos_count = Curso.query.count()
            estudiantes_count = Estudiante.query.count()
            
            print(f"📊 Estado de la base de datos:")
            print(f"   - Cursos: {cursos_count}")
            print(f"   - Estudiantes: {estudiantes_count}")
            
            if cursos_count == 0:
                print("💡 No hay datos. Ejecuta el script mysql_workbench_schema.sql para insertar datos de ejemplo")
            
        except Exception as e:
            print(f"❌ Error al inicializar la base de datos: {e}")
            exit(1)
    
    print("🚀 Iniciando servidor Flask...")
    print("📱 Accede a: http://localhost:8000")
    app.run(debug=True, host='0.0.0.0', port=8000)
