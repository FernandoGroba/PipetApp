from flask import Blueprint, render_template, request, redirect, url_for, session
from app.services.pet_service import MascotaService

pet_bp = Blueprint('pet', __name__)
servicio_mascota = MascotaService()

def login_requerido(f):
    """Decorador para proteger rutas que requieren sesión activa."""
    from functools import wraps
    @wraps(f)
    def decorador(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorador
 
 
@pet_bp.route('/dashboard')
@login_requerido
def dashboard():
    mascotas = servicio_mascota.obtener_por_usuario(session['user_id'])
    return render_template('dashboard.html', mascotas=mascotas)
 
 
@pet_bp.route('/agregar_mascota', methods=['GET', 'POST'])
@login_requerido
def agregar_mascota():
    if request.method == 'POST':
        nombre       = request.form.get('nombre')
        especie      = request.form.get('especie')
        raza         = request.form.get('raza')
        peso         = request.form.get('peso')
        ultima_pipeta = request.form.get('ultima_pipeta')
 
        if servicio_mascota.registrar(session['user_id'], nombre, especie, raza, peso, ultima_pipeta):
            return redirect(url_for('pet.dashboard'))
        else:
            return "Error al guardar la mascota."
 
    return render_template('agregar_mascota.html')
 
 
@pet_bp.route('/mascota/<int:mascota_id>')
@login_requerido
def detalle_mascota(mascota_id):
    mascota = servicio_mascota.obtener_por_id(mascota_id, session['user_id'])
    if not mascota:
        return redirect(url_for('pet.dashboard'))
    return render_template('detalle_mascota.html', mascota=mascota)
 