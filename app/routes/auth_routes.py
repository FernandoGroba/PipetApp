from flask import Blueprint, render_template, request, redirect, url_for, session
from app.services.auth_service import UsuarioServices # Asegúrate de que la ruta sea correcta

# 1. Definimos el Blueprint (es como el "sustituto" de app aquí)
auth_bp = Blueprint('auth', __name__)

# 2. Instanciamos el modelo para poder usarlo
modelo_usuario = UsuarioServices() 

@auth_bp.route('/')
def inicio():
    return redirect(url_for('auth.login'))

@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password = request.form.get('password')

        if modelo_usuario.registrar(nombre, email, password):
            # IMPORTANTE: Al usar Blueprint, se usa 'auth.login'
            return redirect(url_for('auth.login')) 
        else:
            return "Hubo un error al guardar el usuario."
    return render_template('registro.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        usuario_encontrado = modelo_usuario.login(email, password)
        if usuario_encontrado:
            session['user_id'] = usuario_encontrado['id']
            session['username'] = usuario_encontrado['username']
            return redirect(url_for('pet.dashboard')) # O 'main.dashboard' si lo mueves
        else:
            return 'Email o contraseña no encontrada'
    return render_template('login.html')