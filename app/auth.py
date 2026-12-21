# HU01 - Autenticación por perfil (recepcionista, administrador, director).
#
# Decisión coherente con el informe: la autenticación es un aspecto técnico,
# NO parte del modelo de negocio, por eso NO existe tabla de usuarios en la
# base de datos. Los tres usuarios son fijos aquí y la contraseña se guarda
# como hash de werkzeug (nunca en texto plano).
#
# Para generar un hash nuevo (por ejemplo si cambian la clave de prueba):
#   py -c "from werkzeug.security import generate_password_hash as g; print(g('mi_clave'))"
from functools import wraps
import os

from flask import flash, redirect, session, url_for
from werkzeug.security import check_password_hash

# Los hash por defecto corresponden a las contraseñas de prueba del README.
# Cada uno puede reemplazarse con una variable de entorno (AUTH_HASH_...).
USUARIOS = {
    'recepcion': {
        'rol': 'recepcionista',
        'nombre': 'Recepción',
        'hash': os.getenv('AUTH_HASH_RECEPCION',
                          'pbkdf2:sha256:1000000$zqilxVEv5iKiYfCl$53605a5b3e913a3404dffcbd0e1f4d0381b46c281f22bd85404230d969104694'),
    },
    'admin': {
        'rol': 'administrador',
        'nombre': 'Administración',
        'hash': os.getenv('AUTH_HASH_ADMIN',
                          'pbkdf2:sha256:1000000$UHdUYpRmOb1cPRkU$55c99619fe9f3652c96f602cf7ddae135ee3a059607ac2a59e303a807c49b204'),
    },
    'director': {
        'rol': 'director',
        'nombre': 'Dirección',
        'hash': os.getenv('AUTH_HASH_DIRECTOR',
                          'pbkdf2:sha256:1000000$iNeECSg8oggpLP7V$3272eac9156db33d2fe3eacf5c11d21e6f10189560ece8ba383ae36d1772f150'),
    },
}

# Menú que ve cada rol después de iniciar sesión (título, url, historia).
MENUS = {
    'recepcionista': [
        ('HU02 - Pacientes', '/pacientes'),
        ('HU03 - Médicos disponibles', '/disponibilidad'),
        ('HU04 - Costos por tipo de consulta', '/costos'),
        ('HU05 - Descuentos de convenios', '/convenios'),
        ('HU06 - Calcular costo total', '/costo-total'),
        ('HU07 - Agendar cita', '/agendar'),
        ('HU08 - Cancelar cita', '/citas-programadas'),
        ('HU09 - Registrar llegada', '/llegada'),
        ('HU10 - Turno sin cita', '/turno'),
        ('HU11 - Cargar servicios adicionales', '/cargos'),
        ('HU12 - Generar factura', '/facturar'),
        ('HU13 - Deudas', '/deudas'),
    ],
    'administrador': [
        ('HU14 - Tarifas por tipo de consulta', '/admin/tarifas'),
        ('HU15 - Convenios: descuentos y beneficios', '/admin/convenios'),
        ('HU16 - Médicos y horarios', '/admin/medicos'),
        ('HU17 - Catálogos', '/admin/catalogos'),
    ],
    'director': [
        ('HU18 - Servicios y especialidades', '/director/servicios'),
        ('HU19 - Citas de un paciente', '/director/citas-paciente'),
        ('HU20 - Ingresos por servicios del mes', '/director/ingresos'),
        ('HU21 - Ocupación de médicos', '/director/ocupacion'),
        ('HU22 - Servicios más usados y cancelaciones', '/director/servicios-top'),
    ],
}


def validar_login(usuario, clave):
    """Devuelve True si el usuario existe y la clave coincide con el hash."""
    datos = USUARIOS.get(usuario)
    return datos is not None and check_password_hash(datos['hash'], clave)


def rol_requerido(*roles):
    """Decorador para rutas: solo deja entrar a los roles indicados."""
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            if session.get('rol') not in roles:
                flash('Debe iniciar sesión con el perfil adecuado para esa función.', 'error')
                return redirect(url_for('login'))
            return funcion(*args, **kwargs)
        return envoltura
    return decorador
