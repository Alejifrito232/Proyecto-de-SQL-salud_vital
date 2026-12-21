# Centro Médico "Salud Vital" - Aplicación Flask (rutas y pantallas).
# Ninguna ruta arma SQL: los textos SQL viven en app/consultas/*.py y siempre
# se ejecutan parametrizados con %s.
import os
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation

import psycopg2
from flask import Flask, flash, redirect, render_template, request, session, url_for

from auth import MENUS, rol_requerido, validar_login
from consultas import citas, catalogos, convenios, disponibilidad, facturacion, medicos, pacientes, reportes

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'clave-secreta-de-prueba')

ROLES = {'recepcion': 'recepcionista', 'admin': 'administrador', 'director': 'director'}


# ------------------------- utilidades comunes -------------------------

def texto(clave):
    # Lee un campo del formulario sin espacios sobrantes.
    return request.form.get(clave, '').strip() if request.method == 'POST' else request.args.get(clave, '').strip()


def fecha_de(valor):
    # Convierte 'AAAA-MM-DD' a date; None si viene vacío o mal formado.
    try:
        return datetime.strptime(valor, '%Y-%m-%d').date() if valor else None
    except ValueError:
        return None


def hora_de(valor):
    # Convierte 'HH:MM' a time; None si viene vacío o mal formado.
    try:
        return datetime.strptime(valor, '%H:%M').time() if valor else None
    except ValueError:
        return None


def numero_de(valor):
    # Convierte un texto a Decimal; None si no es un número.
    try:
        return Decimal(valor.replace(',', '.')) if valor else None
    except InvalidOperation:
        return None


def lista_telefonos(valor):
    # Los teléfonos del formulario vienen separados por comas.
    return [t.strip() for t in valor.split(',') if t.strip()] if valor else []


def error_amigable(excepcion):
    # Traduce los errores típicos de PostgreSQL a un mensaje claro en español.
    if isinstance(excepcion, psycopg2.errors.UniqueViolation):
        return 'No se pudo guardar: ya existe un registro con ese código o nombre.'
    if isinstance(excepcion, psycopg2.errors.ForeignKeyViolation):
        return 'No se puede eliminar o guardar: hay registros en uso (tienen datos asociados).'
    if isinstance(excepcion, psycopg2.errors.CheckViolation):
        return 'El valor no cumple una regla de la base de datos (por ejemplo, un número fuera de rango).'
    return 'Error en la base de datos: ' + str(excepcion).splitlines()[0]


# ----------------------------- HU01: login -----------------------------

@app.route('/')
def inicio():
    if session.get('rol'):
        return redirect(url_for('menu'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    # HU01 - Acceso por perfil con credenciales de auth.py.
    if request.method == 'POST':
        usuario = texto('usuario')
        clave = request.form.get('clave', '')
        if validar_login(usuario, clave):
            session['usuario'] = usuario
            session['rol'] = ROLES[usuario]
            session['nombre'] = usuario.capitalize()
            flash('Bienvenido, ' + session['nombre'] + '. Sesión iniciada como ' + session['rol'] + '.', 'ok')
            return redirect(url_for('menu'))
        flash('Usuario o contraseña incorrectos. Intente de nuevo.', 'error')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada.', 'ok')
    return redirect(url_for('login'))


@app.route('/menu')
def menu():
    # HU01 - Menú con las funciones del rol del usuario.
    if not session.get('rol'):
        return redirect(url_for('login'))
    return render_template('menu.html', menu=MENUS[session['rol']], rol=session['rol'])


# ------------------- Recepcionista (HU02 a HU13) ------------------------

@app.route('/pacientes')
@rol_requerido('recepcionista')
def pacientes_lista():
    # HU02 - Listado y búsqueda de pacientes.
    q = texto('q')
    return render_template('pacientes_lista.html', pacientes=pacientes.listar_pacientes(q), q=q)


@app.route('/pacientes/nuevo', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def paciente_nuevo():
    # HU02 - Formulario de registro de paciente.
    datos = {}
    if request.method == 'POST':
        datos = formulario_paciente()
        try:
            operacion = pacientes.guardar(datos, lista_telefonos(datos['telefonos']), True)
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('pacientes_lista'))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    return render_template('paciente_form.html', v=datos, es_nuevo=True,
                           aseguradoras=pacientes.aseguradoras(),
                           convenios=pacientes.convenios())


@app.route('/pacientes/<identificacion>/editar', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def paciente_editar(identificacion):
    # HU02 - Actualización del paciente y su subtipo.
    ficha = pacientes.detalle(identificacion)
    if ficha is None:
        flash('El paciente no existe.', 'error')
        return redirect(url_for('pacientes_lista'))
    datos = plano_desde_detalle(ficha)
    if request.method == 'POST':
        datos = formulario_paciente()
        datos['identificacion'] = identificacion  # la llave no se cambia
        try:
            operacion = pacientes.guardar(datos, lista_telefonos(datos['telefonos']), False)
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('pacientes_lista'))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    return render_template('paciente_form.html', v=datos, es_nuevo=False,
                           aseguradoras=pacientes.aseguradoras(),
                           convenios=pacientes.convenios())


def formulario_paciente():
    # HU02 - Lee el formulario del paciente en un diccionario plano.
    return {
        'identificacion': texto('identificacion'),
        'nombres': texto('nombres'),
        'apellidos': texto('apellidos'),
        'fecha_nacimiento': fecha_de(texto('fecha_nacimiento')),
        'calle': texto('calle'),
        'barrio': texto('barrio'),
        'ciudad': texto('ciudad'),
        'categoria': texto('categoria'),
        'id_codeudor': texto('id_codeudor'),
        'codigo_aseguradora': texto('codigo_aseguradora'),
        'numero_afiliacion': texto('numero_afiliacion'),
        'codigo_convenio': texto('codigo_convenio'),
        'codigo_carnet': texto('codigo_carnet'),
        'telefonos': texto('telefonos'),
    }


def plano_desde_detalle(ficha):
    # HU02 - Pasa la ficha completa a los campos planos del formulario.
    afiliado = ficha.get('afiliado') or {}
    convenio = ficha.get('convenio') or {}
    return {
        'identificacion': ficha['identificacion'],
        'nombres': ficha['nombres'],
        'apellidos': ficha['apellidos'],
        'fecha_nacimiento': ficha['fecha_nacimiento'],
        'calle': ficha['calle'],
        'barrio': ficha['barrio'],
        'ciudad': ficha['ciudad'],
        'categoria': ficha['categoria'],
        'id_codeudor': ficha['id_codeudor'] or '',
        'codigo_aseguradora': afiliado.get('codigo', ''),
        'numero_afiliacion': afiliado.get('numero_afiliacion', ''),
        'codigo_convenio': convenio.get('codigo_convenio', ''),
        'codigo_carnet': convenio.get('codigo_carnet', ''),
        'telefonos': ', '.join(ficha['telefonos']),
    }


@app.route('/pacientes/<identificacion>')
@rol_requerido('recepcionista')
def paciente_detalle(identificacion):
    # HU02 - Ficha completa del paciente.
    ficha = pacientes.detalle(identificacion)
    if ficha is None:
        flash('El paciente no existe.', 'error')
        return redirect(url_for('pacientes_lista'))
    return render_template('paciente_detalle.html', paciente=ficha)


@app.route('/pacientes/<identificacion>/eliminar', methods=['POST'])
@rol_requerido('recepcionista')
def paciente_eliminar(identificacion):
    # HU02 - Eliminar paciente (la base lo impide si tiene citas o es codeudor).
    try:
        operacion = pacientes.eliminar(identificacion)
    except psycopg2.Error as error:
        operacion = (False, error_amigable(error))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('pacientes_lista'))


@app.route('/disponibilidad', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def disponibilidad_pantalla():
    # HU03 - Médicos disponibles por especialidad, fecha y hora.
    resultado_busqueda = None
    especialidades = catalogos.listar('especialidad')
    if request.method == 'POST':
        fecha = fecha_de(texto('fecha'))
        hora = hora_de(texto('hora'))
        if not fecha or not hora:
            flash('Indique la fecha y la hora (HH:MM).', 'error')
        else:
            # Se verifica una ventana de 60 minutos: conservador, así no
            # aparecen médicos que se queden cortos para la cita.
            libres = disponibilidad.medicos_disponibles(texto('especialidad'), fecha, hora, 60)
            resultado_busqueda = {'fecha': fecha, 'hora': hora, 'libres': libres}
    return render_template('disponibilidad.html', especialidades=especialidades,
                           resultado=resultado_busqueda,
                           hoy=date.today().isoformat())


@app.route('/costos')
@rol_requerido('recepcionista')
def costos():
    # HU04 - Costo vigente de cada tipo de consulta.
    return render_template('costos.html', tipos=catalogos.costos_tipos())


@app.route('/convenios')
@rol_requerido('recepcionista')
def convenios_buscar():
    # HU05 - Búsqueda de convenios por empresa o código, con su detalle.
    q = texto('q')
    codigo = texto('codigo')
    lista = convenios.buscar(q)
    detalle = convenios.detalle(codigo) if codigo else None
    return render_template('convenios.html', lista=lista, detalle=detalle, q=q,
                           codigo=codigo, hoy=date.today())


@app.route('/costo-total', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def costo_total():
    # HU06 - Valor base, descuento y total para un paciente y tipo de consulta.
    calculo = None
    error = ''
    tipos = catalogos.costos_tipos()
    if request.method == 'POST':
        fecha = fecha_de(texto('fecha')) or date.today()
        calculo, error = convenios.calcular_costo_total(texto('identificacion'), texto('codigo_tipo'), fecha)
        if error:
            calculo = None
            flash(error, 'error')
    return render_template('costo_total.html', tipos=tipos, resultado=calculo,
                           hoy=date.today().isoformat())


@app.route('/agendar', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def agendar():
    # HU07 - Agenda una cita (rechaza cruces y horarios fuera de franja).
    if request.method == 'POST':
        fecha = fecha_de(texto('fecha'))
        hora = hora_de(texto('hora'))
        if not fecha or not hora:
            flash('Indique una fecha y una hora válidas.', 'error')
            return redirect(url_for('agendar'))
        try:
            operacion = citas.agendar(fecha, hora, texto('identificacion'),
                                      texto('id_medico'), texto('codigo_tipo'))
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('menu'))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    return render_template('agendar.html', medicos=medicos.listar(),
                           tipos=catalogos.costos_tipos(), hoy=date.today().isoformat())


@app.route('/citas-programadas')
@rol_requerido('recepcionista')
def citas_programadas_pantalla():
    # HU08 - Citas pendientes desde hoy, con botón de cancelar.
    return render_template('citas_programadas.html', citas=citas.citas_programadas())


@app.route('/cancelar/<int:codigo>', methods=['POST'])
@rol_requerido('recepcionista')
def cancelar(codigo):
    # HU08 - Cancela la cita (nunca la borra).
    try:
        operacion = citas.cancelar(codigo)
    except psycopg2.Error as error:
        operacion = (False, error_amigable(error))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('citas_programadas_pantalla'))


@app.route('/llegada', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def llegada():
    # HU09 - Registrar la llegada del paciente: se busca por identificación.
    pendientes = None
    if request.method == 'POST' and texto('buscar'):
        pendientes = citas.citas_pendientes_de_hoy(texto('identificacion'))
        if not pendientes:
            flash('Ese paciente no tiene citas programadas para hoy.', 'error')
    if request.method == 'POST' and texto('confirmar'):
        codigo = int(texto('confirmar'))
        try:
            operacion = citas.registrar_llegada(codigo)
        except psycopg2.Error as error:
            operacion = (False, error_amigable(error))
        flash(operacion[1], 'ok' if operacion[0] else 'error')
        return redirect(url_for('llegada'))
    return render_template('llegada.html', pendientes=pendientes, hoy=date.today().isoformat())


@app.route('/turno', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def turno():
    # HU10 - Turno para paciente que llega sin cita (solo médicos disponibles).
    if request.method == 'POST':
        try:
            operacion = citas.asignar_turno(texto('identificacion'), texto('id_medico'),
                                            texto('codigo_tipo'))
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('menu'))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    libres = disponibilidad.medicos_disponibles('', date.today(), datetime.now().time(), 30)
    return render_template('turno.html', medicos_libres=libres,
                           medicos=medicos.listar(), tipos=catalogos.costos_tipos())


@app.route('/cargos')
@rol_requerido('recepcionista')
def cargos_lista():
    # HU11 - Citas en curso para cargarles servicios.
    return render_template('cargos_lista.html', citas=citas.citas_en_curso())


@app.route('/cargos/<int:codigo>', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def cargo_agregar(codigo):
    # HU11 - Agregar un servicio adicional a una cita en curso.
    if request.method == 'POST':
        cantidad = numero_de(texto('cantidad'))
        if cantidad is None:
            flash('La cantidad debe ser un número.', 'error')
            return redirect(url_for('cargo_agregar', codigo=codigo))
        try:
            operacion = facturacion.agregar_cargo(codigo, texto('codigo_servicio'), int(cantidad))
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('cargo_agregar', codigo=codigo))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    cita = citas.obtener(codigo)
    return render_template('cargo_form.html', cita=cita,
                           cargos=facturacion.detalle(codigo)['cargos'] if cita else [],
                           servicios=catalogos.listar('servicio'))


@app.route('/facturar')
@rol_requerido('recepcionista')
def facturar_lista():
    # HU12 - Citas en curso listas para facturar.
    return render_template('facturar_lista.html', citas=citas.citas_en_curso())


@app.route('/facturar/<int:codigo>', methods=['GET', 'POST'])
@rol_requerido('recepcionista')
def facturar(codigo):
    # HU12/HU13 - Muestra el detalle y genera la factura con la deuda (si aplica).
    datos = facturacion.detalle(codigo)
    if datos is None:
        flash('La cita no existe.', 'error')
        return redirect(url_for('facturar_lista'))
    if request.method == 'POST':
        pagado = numero_de(texto('pagado'))
        if pagado is None:
            flash('Indique el valor pagado (puede ser 0).', 'error')
            return redirect(url_for('facturar', codigo=codigo))
        try:
            operacion = facturacion.facturar(codigo, pagado)
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('menu'))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    return render_template('facturar.html', datos=datos)


@app.route('/deudas')
@rol_requerido('recepcionista')
def deudas():
    # HU13 - Deudas pendientes, con filtro opcional por identificación.
    q = texto('q')
    return render_template('deudas.html', deudas=facturacion.deudas_pendientes(q), q=q)


@app.route('/deudas/<int:numero>/pagar', methods=['POST'])
@rol_requerido('recepcionista')
def deuda_pagar(numero):
    # HU13 - Marca la deuda como PAGADA.
    try:
        operacion = facturacion.marcar_pagada(numero)
    except psycopg2.Error as error:
        operacion = (False, error_amigable(error))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('deudas'))


# --------------------- Administrador (HU14 a HU17) ----------------------

@app.route('/admin/tarifas', methods=['GET', 'POST'])
@rol_requerido('administrador')
def admin_tarifas():
    # HU14 - Cambiar el costo (y la duración) de los tipos de consulta.
    if request.method == 'POST':
        costo = numero_de(texto('costo'))
        duracion = numero_de(texto('duracion'))
        if costo is None or costo <= 0:
            flash('El costo debe ser un número mayor que cero.', 'error')
        elif duracion is None or duracion <= 0:
            flash('La duración debe ser un número mayor que cero.', 'error')
        else:
            try:
                # HU14: se cambia solo el catálogo; las facturas ya emitidas
                # guardaron su costo_aplicado, así que no se tocan.
                catalogos.actualizar('tipo_consulta', texto('codigo'),
                                     [texto('nombre'), costo, int(duracion)])
                flash('Tarifa actualizada. Las facturas anteriores no cambian (guardan su costo histórico).', 'ok')
            except psycopg2.Error as error:
                flash(error_amigable(error), 'error')
    return render_template('admin_tarifas.html', tipos=catalogos.costos_tipos())


@app.route('/admin/convenios')
@rol_requerido('administrador')
def admin_convenios():
    # HU15 - Lista de convenios con su detalle de descuentos y beneficios.
    codigo = texto('codigo')
    return render_template('admin_convenios.html', lista=convenios.buscar(''),
                           detalle=convenios.detalle(codigo) if codigo else None,
                           empresas=convenios.empresas(), tipos=catalogos.costos_tipos(),
                           codigo=codigo)


@app.route('/admin/convenios/crear', methods=['POST'])
@rol_requerido('administrador')
def admin_convenio_crear():
    # HU15 - Convenio nuevo (código, empresa y vigencia).
    operacion = convenios.crear_convenio(texto('codigo'), texto('nit'),
                                         fecha_de(texto('fecha_inicio')), fecha_de(texto('fecha_fin')))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('admin_convenios'))


@app.route('/admin/convenios/fechas', methods=['POST'])
@rol_requerido('administrador')
def admin_convenio_fechas():
    # HU15 - Renovar la vigencia de un convenio.
    operacion = convenios.actualizar_fechas(texto('codigo'), fecha_de(texto('fecha_inicio')),
                                           fecha_de(texto('fecha_fin')))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('admin_convenios', codigo=texto('codigo')))


@app.route('/admin/convenios/eliminar', methods=['POST'])
@rol_requerido('administrador')
def admin_convenio_eliminar():
    # HU15 - Eliminar convenio (falla si hay pacientes o descuentos asociados).
    try:
        convenios.eliminar_convenio(texto('codigo'))
        flash('Convenio eliminado.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_convenios'))


@app.route('/admin/convenios/descuento', methods=['POST'])
@rol_requerido('administrador')
def admin_descuento_agregar():
    # HU15 - Nuevo descuento del convenio para un tipo de consulta.
    porcentaje = numero_de(texto('porcentaje'))
    if porcentaje is None:
        flash('El porcentaje debe ser un número entre 0 y 100.', 'error')
        return redirect(url_for('admin_convenios', codigo=texto('codigo')))
    operacion = (False, 'Error inesperado.')
    try:
        operacion = convenios.agregar_descuento(texto('codigo'), texto('codigo_tipo'), porcentaje)
    except psycopg2.Error as error:
        operacion = (False, error_amigable(error))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('admin_convenios', codigo=texto('codigo')))


@app.route('/admin/convenios/descuento/quitar', methods=['POST'])
@rol_requerido('administrador')
def admin_descuento_quitar():
    # HU15 - Quitar un descuento pactado.
    try:
        convenios.quitar_descuento(texto('codigo'), texto('codigo_tipo'))
        flash('Descuento eliminado.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_convenios', codigo=texto('codigo')))


@app.route('/admin/convenios/beneficio', methods=['POST'])
@rol_requerido('administrador')
def admin_beneficio_agregar():
    # HU15 - Agregar beneficio al convenio.
    operacion = (False, 'Error inesperado.')
    try:
        operacion = convenios.agregar_beneficio(texto('codigo'), texto('beneficio'))
    except psycopg2.Error as error:
        operacion = (False, error_amigable(error))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('admin_convenios', codigo=texto('codigo')))


@app.route('/admin/convenios/beneficio/quitar', methods=['POST'])
@rol_requerido('administrador')
def admin_beneficio_quitar():
    # HU15 - Quitar beneficio del convenio.
    try:
        convenios.quitar_beneficio(texto('codigo'), texto('beneficio'))
        flash('Beneficio eliminado.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_convenios', codigo=texto('codigo')))


@app.route('/admin/medicos')
@rol_requerido('administrador')
def admin_medicos():
    # HU16 - Listado de médicos con su ficha (especialidades, teléfonos, horarios).
    codigo = texto('codigo')
    return render_template('admin_medicos.html', medicos=medicos.listar(),
                           detalle=medicos.detalle(codigo) if codigo else None,
                           codigo=codigo)


@app.route('/admin/medicos/nuevo', methods=['GET', 'POST'])
@rol_requerido('administrador')
def admin_medico_nuevo():
    # HU16 - Alta de médico con sus especialidades y teléfonos.
    if request.method == 'POST':
        datos = {
            'identificacion': texto('identificacion'),
            'nombres': texto('nombres'),
            'apellidos': texto('apellidos'),
            'registro_medico': texto('registro_medico'),
            'id_supervisor': texto('id_supervisor'),
        }
        especialidades = request.form.getlist('especialidades')
        try:
            operacion = medicos.guardar(datos, especialidades,
                                        lista_telefonos(texto('telefonos')), True)
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('admin_medicos', codigo=datos['identificacion']))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    return render_template('medico_form.html', medico={}, es_nuevo=True,
                           especiales_marcadas=[], telefono_texto='',
                           especialidades=catalogos.listar('especialidad'),
                           otros=medicos.listar())


@app.route('/admin/medicos/<identificacion>/editar', methods=['GET', 'POST'])
@rol_requerido('administrador')
def admin_medico_editar(identificacion):
    # HU16 - Edición de médico, teléfonos y especialidades.
    actual = medicos.detalle(identificacion)
    if actual is None:
        flash('El médico no existe.', 'error')
        return redirect(url_for('admin_medicos'))
    marcadas = [e['codigo_especialidad'] for e in actual['especialidades']]
    telefono_texto = ', '.join(actual['telefonos'])
    if request.method == 'POST':
        datos = {
            'identificacion': identificacion,
            'nombres': texto('nombres'),
            'apellidos': texto('apellidos'),
            'registro_medico': texto('registro_medico'),
            'id_supervisor': texto('id_supervisor'),
        }
        # Si algo falla, el formulario se muestra con lo que se acaba de escribir.
        marcadas = request.form.getlist('especialidades')
        telefono_texto = texto('telefonos')
        try:
            operacion = medicos.guardar(datos, request.form.getlist('especialidades'),
                                        lista_telefonos(telefono_texto), False)
            flash(operacion[1], 'ok' if operacion[0] else 'error')
            if operacion[0]:
                return redirect(url_for('admin_medicos', codigo=identificacion))
        except psycopg2.Error as error:
            flash(error_amigable(error), 'error')
    return render_template('medico_form.html', medico=actual, es_nuevo=False,
                           especiales_marcadas=marcadas, telefono_texto=telefono_texto,
                           especialidades=catalogos.listar('especialidad'),
                           otros=medicos.listar())


@app.route('/admin/medicos/<identificacion>/eliminar', methods=['POST'])
@rol_requerido('administrador')
def admin_medico_eliminar(identificacion):
    # HU16 - Eliminar médico (falla si tiene consultas registradas).
    try:
        medicos.eliminar(identificacion)
        flash('Médico eliminado.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_medicos'))


@app.route('/admin/medicos/<identificacion>/franja', methods=['POST'])
@rol_requerido('administrador')
def admin_franja_agregar(identificacion):
    # HU16 - Agregar franja horaria al médico.
    dia = numero_de(texto('dia'))
    operacion = medicos.agregar_franja(identificacion, int(dia or 0),
                                       hora_de(texto('hora_inicio')), hora_de(texto('hora_fin')))
    flash(operacion[1], 'ok' if operacion[0] else 'error')
    return redirect(url_for('admin_medicos', codigo=identificacion))


@app.route('/admin/medicos/franja/eliminar', methods=['POST'])
@rol_requerido('administrador')
def admin_franja_eliminar():
    # HU16 - Quitar franja horaria del médico.
    medicos.eliminar_franja(texto('id_medico'), int(texto('consecutivo')))
    flash('Franja eliminada.', 'ok')
    return redirect(url_for('admin_medicos', codigo=texto('id_medico')))


@app.route('/admin/catalogos')
@rol_requerido('administrador')
def admin_catalogos():
    # HU17 - Los cinco catálogos con sus formularios.
    return render_template('admin_catalogos.html',
                           listas={nombre: catalogos.listar(nombre)
                                   for nombre in ('aseguradora', 'especialidad', 'servicio',
                                                  'tipo_consulta', 'empresa')},
                           telefonos={fila['nit']: [t['telefono'] for t in
                                                    catalogos.obtener_telefonos_empresa(fila['nit'])]
                                      for fila in catalogos.listar('empresa')})


@app.route('/admin/catalogos/crear', methods=['POST'])
@rol_requerido('administrador')
def admin_catalogo_crear():
    # HU17 - Alta en el catálogo indicado (los campos que no aplican se ignoran).
    catalogo = texto('catalogo')
    datos = construir_datos_catalogo(catalogo, crear=True)
    try:
        catalogos.crear(catalogo, datos)
        flash('Registro creado en ' + catalogo + '.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_catalogos'))


@app.route('/admin/catalogos/actualizar', methods=['POST'])
@rol_requerido('administrador')
def admin_catalogo_actualizar():
    # HU17 - Cambio de un registro del catálogo indicado.
    catalogo = texto('catalogo')
    codigo = texto('codigo')
    datos = construir_datos_catalogo(catalogo, crear=False)
    try:
        catalogos.actualizar(catalogo, codigo, datos)
        flash('Registro actualizado.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_catalogos'))


@app.route('/admin/catalogos/eliminar', methods=['POST'])
@rol_requerido('administrador')
def admin_catalogo_eliminar():
    # HU17 - Baja de un registro (la base avisa si está en uso).
    catalogo = texto('catalogo')
    try:
        catalogos.eliminar(catalogo, texto('codigo'))
        flash('Registro eliminado.', 'ok')
    except psycopg2.Error as error:
        flash(error_amigable(error), 'error')
    return redirect(url_for('admin_catalogos'))


def construir_datos_catalogo(catalogo, crear):
    # HU17 - Arma la lista de valores según el catálogo (sin SQL dinámico).
    # Al crear, el primer valor es siempre la llave (codigo o nit).
    nombre = texto('nombre')
    costo = numero_de(texto('costo'))
    duracion = numero_de(texto('duracion_minutos'))
    codigo = texto('codigo')
    if catalogo in ('aseguradora', 'especialidad'):
        return [codigo, nombre] if crear else [nombre]
    if catalogo == 'servicio':
        return [codigo, nombre, costo] if crear else [nombre, costo]
    if catalogo == 'tipo_consulta':
        datos = [nombre, costo, int(duracion or 0)]
        return [codigo] + datos if crear else datos
    if catalogo == 'empresa':
        telefonos = lista_telefonos(texto('telefonos'))
        return [texto('nit'), nombre, telefonos] if crear else [nombre, telefonos]
    return [nombre]


@app.errorhandler(psycopg2.Error)
def manejar_error_base(error):
    # Red de seguridad: si alguna ruta no captura el error de PostgreSQL,
    # se muestra igual el mensaje claro en español y se vuelve a la pantalla.
    flash(error_amigable(error), 'error')
    return redirect(request.referrer or url_for('menu'))


# ------------------------- Director (HU18 a HU22) -----------------------

@app.route('/director/servicios')
@rol_requerido('director')
def dir_servicios():
    # HU18 - Listado de servicios y de especialidades con sus médicos.
    servicios, agrupadas = reportes.servicios_y_especialidades()
    return render_template('dir_servicios.html', servicios=servicios, agrupadas=agrupadas)


@app.route('/director/citas-paciente')
@rol_requerido('director')
def dir_citas_paciente():
    # HU19 - Citas de un paciente con filtros de fechas y estado.
    lista = None
    ficha = None
    identificacion = texto('identificacion')
    if identificacion:
        ficha = pacientes.obtener(identificacion)
        desde = fecha_de(texto('desde'))
        hasta = fecha_de(texto('hasta'))
        estado = texto('estado')
        lista = citas.citas_de_paciente(identificacion, desde, hasta, estado)
        if ficha is None:
            flash('El paciente no existe.', 'error')
    return render_template('dir_citas_paciente.html', lista=lista, ficha=ficha,
                           hoy=date.today().isoformat())


@app.route('/director/ingresos')
@rol_requerido('director')
def dir_ingresos():
    # HU20 - Consolidado mensual de ingresos por servicios adicionales.
    filas, total = None, None
    mes = numero_de(texto('mes'))
    anio = numero_de(texto('anio'))
    if mes and anio and 1 <= int(mes) <= 12:
        filas, total = reportes.ingresos_del_mes(int(mes), int(anio))
    return render_template('dir_ingresos.html', filas=filas, total=total,
                           mes_actual=date.today().month, anio_actual=date.today().year,
                           mes=mes, anio=anio)


@app.route('/director/ocupacion')
@rol_requerido('director')
def dir_ocupacion():
    # HU21 - Horas atendidas vs horas disponibles, por periodo y especialidad.
    filas = None
    desde = fecha_de(texto('desde'))
    hasta = fecha_de(texto('hasta'))
    if desde and hasta and hasta >= desde:
        filas = reportes.ocupacion(desde, hasta, texto('especialidad'))
    elif request.args:
        flash('Indique un periodo válido (fecha inicio y fecha fin).', 'error')
    return render_template('dir_ocupacion.html', filas=filas,
                           especialidades=catalogos.listar('especialidad'),
                           especialidad=texto('especialidad'),
                           desde=desde.isoformat() if desde else '',
                           hasta=hasta.isoformat() if hasta else '')


@app.route('/director/servicios-top')
@rol_requerido('director')
def dir_servicios_top():
    # HU22 - Servicios más solicitados y tasa de cancelación del periodo.
    servicios = None
    canceladas = total = tasa = None
    desde = fecha_de(texto('desde'))
    hasta = fecha_de(texto('hasta'))
    if request.args:
        servicios = reportes.top_servicios(desde, hasta)
        canceladas, total, tasa = reportes.tasa_cancelacion(desde, hasta)
    return render_template('dir_servicios_top.html', servicios=servicios,
                           canceladas=canceladas, total=total, tasa=tasa,
                           desde=desde.isoformat() if desde else '',
                           hasta=hasta.isoformat() if hasta else '')


# Arranque local: py app/app.py  (usa Flask en modo desarrollo)
if __name__ == '__main__':
    app.run(debug=True, port=5000)
