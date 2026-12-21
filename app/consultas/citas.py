# HU07 a HU10 y HU19 - Citas: agendar, cancelar, llegada, turno sin cita,
# listado de citas de un paciente y listas de apoyo para las pantallas.
from datetime import date, datetime, timedelta

from db import consultar, transaccion

from consultas import catalogos, convenios, pacientes


# HU07/HU10 (agendar / asignar_turno) - Inserta la cita nueva y devuelve su código.
# numero_turno y hora_llegada entran NULL cuando la cita es agendada normal.
SQL_INSERCION = """
    INSERT INTO consulta (fecha, hora, estado, numero_turno, hora_llegada,
                          descuento_aplicado, costo_aplicado,
                          id_paciente, id_medico, codigo_tipo)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    RETURNING codigo_consulta
"""

# HU08/HU11/HU12 (obtener / validaciones) - Todas las columnas de una cita.
SQL_OBTENER = """
    SELECT codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada,
           descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo
    FROM consulta
    WHERE codigo_consulta = %s
"""

# HU08 (citas_programadas) - Citas pendientes desde hoy, con nombre del tipo.
SQL_PROGRAMADAS = """
    SELECT codigo_consulta, fecha, hora, id_paciente, id_medico,
           codigo_tipo, estado
    FROM consulta
    WHERE estado = 'PROGRAMADA' AND fecha >= %s
    ORDER BY fecha, hora
"""

# HU11/HU12 (citas_en_curso) - Citas en curso del día para facturar o cobrar.
SQL_EN_CURSO = """
    SELECT codigo_consulta, fecha, hora, id_paciente, id_medico,
           codigo_tipo, numero_turno
    FROM consulta
    WHERE estado = 'EN_CURSO'
    ORDER BY codigo_consulta DESC
"""

# HU08 (cancelar) - Cambia el estado; nunca se borra la fila (regla del informe).
SQL_CANCELAR = """
    UPDATE consulta
    SET estado = 'CANCELADA'
    WHERE codigo_consulta = %s
"""

# HU09 (registrar_llegada) - Llega el paciente: guarda la hora y pasa a EN_CURSO.
SQL_LLEGADA = """
    UPDATE consulta
    SET estado = 'EN_CURSO', hora_llegada = %s
    WHERE codigo_consulta = %s
"""

# HU09 (registrar_llegada) - Citas programadas de un paciente para hoy.
SQL_CITAS_PACIENTE_HOY = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.id_medico, t.nombre AS tipo
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    WHERE c.id_paciente = %s AND c.fecha = %s AND c.estado = 'PROGRAMADA'
    ORDER BY c.hora
"""

# HU10 (asignar_turno) - Último turno asignado en una fecha (para +1).
SQL_MAX_TURNO = """
    SELECT COALESCE(MAX(numero_turno), 0) AS ultimo
    FROM consulta
    WHERE fecha = %s
"""

# HU07/HU10 (validaciones) - Franjas del médico en el día de la semana pedido.
SQL_FRANJAS_MEDICO = """
    SELECT hora_inicio, hora_fin
    FROM horario
    WHERE id_medico = %s AND dia = %s
    ORDER BY hora_inicio
"""

# HU07/HU10 (validaciones) - Horas ocupadas del médico en la fecha dada.
SQL_CITAS_MEDICO_DIA = """
    SELECT c.hora, t.duracion_minutos
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    WHERE c.fecha = %s AND c.id_medico = %s
      AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO')
"""

# HU16 (formulario de citas) - Combo de médicos.
SQL_LISTA_MEDICOS = """
    SELECT identificacion, nombres, apellidos
    FROM medico
    ORDER BY apellidos, nombres
"""

# HU19 (citas_de_paciente) - Historial de citas con filtros opcionales de
# fecha y estado (patrón fijo "%s = '' OR ...", sin SQL dinámico).
SQL_CITAS_DE_PACIENTE = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.estado, c.numero_turno,
           c.id_medico, t.nombre AS tipo
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    JOIN medico m ON m.identificacion = c.id_medico
    WHERE c.id_paciente = %s
      AND (%s = '' OR c.fecha >= %s)
      AND (%s = '' OR c.fecha <= %s)
      AND (%s = '' OR c.estado = %s)
    ORDER BY c.fecha DESC, c.hora DESC
"""

# Apoyo de pantallas (HU08/HU09/HU12...) - Nombre de todos los pacientes.
SQL_MAPA_PACIENTES = """
    SELECT identificacion, nombres, apellidos
    FROM paciente
"""

# Apoyo de pantallas - Nombre de todos los médicos.
SQL_MAPA_MEDICOS = """
    SELECT identificacion, nombres, apellidos
    FROM medico
"""


def _nombre_paciente():
    # Mapa {identificacion: nombre completo} para mostrar en las tablas.
    return {f['identificacion']: f['nombres'] + ' ' + f['apellidos']
            for f in consultar(SQL_MAPA_PACIENTES)}


def _nombre_medico():
    # Mapa {identificacion: nombre completo} del médico.
    return {f['identificacion']: f['nombres'] + ' ' + f['apellidos']
            for f in consultar(SQL_MAPA_MEDICOS)}


def obtener(codigo):
    # Una cita por código o None.
    filas = consultar(SQL_OBTENER, (codigo,))
    return filas[0] if filas else None


def tipos_de_cita():
    # Para los combos de las pantallas de citas.
    return catalogos.costos_tipos()


def lista_medicos():
    # Para los combos de las pantallas de citas.
    return consultar(SQL_LISTA_MEDICOS)


def validar_fecha_hora(fecha, hora, id_medico, duracion_minutos):
    # HU07/HU10 - Comprueba que la hora cae dentro de una franja del médico
    # y que no se cruza con otra cita PROGRAMADA o EN_CURSO. '' si todo bien.
    inicio = datetime.combine(fecha, hora)
    fin = inicio + timedelta(minutes=duracion_minutos)
    franjas = consultar(SQL_FRANJAS_MEDICO, (id_medico, fecha.isoweekday()))
    if not franjas:
        return 'El médico no trabaja ese día.'
    dentro = any(datetime.combine(fecha, f['hora_inicio']) <= inicio
                 and fin <= datetime.combine(fecha, f['hora_fin'])
                 for f in franjas)
    if not dentro:
        return 'La hora pedida queda fuera del horario del médico.'
    for fila in consultar(SQL_CITAS_MEDICO_DIA, (fecha, id_medico)):
        o_ini = datetime.combine(fecha, fila['hora'])
        o_fin = o_ini + timedelta(minutes=int(fila['duracion_minutos']))
        if max(inicio, o_ini) < min(fin, o_fin):
            return 'El médico ya tiene otra cita a esa hora (se cruza).'
    return ''


def agendar(fecha, hora, id_paciente, id_medico, codigo_tipo):
    # HU07 - Agenda la cita en estado PROGRAMADA; rechaza cruces de horario.
    paciente = pacientes.obtener(id_paciente)
    if paciente is None:
        return False, 'El paciente no existe. Registrelo primero.'
    tipo = catalogos.obtener_tipo(codigo_tipo)
    if tipo is None:
        return False, 'El tipo de consulta no existe.'
    error = validar_fecha_hora(fecha, hora, id_medico, tipo['duracion_minutos'])
    if error:
        return False, error
    # Regla del informe: costo histórico + descuento solo de convenio vigente.
    descuento = convenios.descuento_vigente(id_paciente, codigo_tipo, fecha)
    fila = (fecha, hora, 'PROGRAMADA', None, None,
            descuento, tipo['costo'], id_paciente, id_medico, codigo_tipo)
    resultados = transaccion([(SQL_INSERCION, fila)])
    codigo = resultados[0][0]
    return True, 'Cita ' + str(codigo) + ' agendada correctamente.'


def citas_programadas():
    # HU08 - Lista las citas pendientes desde hoy (con nombres ya puestos).
    hoy = date.today()
    nombres_p = _nombre_paciente()
    nombres_m = _nombre_medico()
    filas = []
    for cita in consultar(SQL_PROGRAMADAS, (hoy,)):
        filas.append(dict(cita,
                          paciente=nombres_p.get(cita['id_paciente'], ''),
                          medico=nombres_m.get(cita['id_medico'], '')))
    return filas


def cancelar(codigo):
    # HU08 - Cancela solo citas PROGRAMADA (nunca borra la fila).
    cita = obtener(codigo)
    if cita is None:
        return False, 'La cita no existe.'
    if cita['estado'] != 'PROGRAMADA':
        return False, 'Solo se puede cancelar una cita en estado PROGRAMADA.'
    transaccion([(SQL_CANCELAR, (codigo,))])
    return True, 'Cita cancelada. El horario del medico vuelve a estar libre.'


def citas_pendientes_de_hoy(id_paciente):
    # HU09 - Muestra las citas PROGRAMADA del paciente en la fecha de hoy.
    filas = consultar(SQL_CITAS_PACIENTE_HOY, (id_paciente, date.today()))
    nombres_m = _nombre_medico()
    return [dict(f, medico=nombres_m.get(f['id_medico'], '')) for f in filas]


def registrar_llegada(codigo):
    # HU09 - Registra la llegada: hora actual y estado EN_CURSO.
    cita = obtener(codigo)
    if cita is None:
        return False, 'La cita no existe.'
    if cita['estado'] != 'PROGRAMADA':
        return False, 'Solo se registra la llegada de una cita PROGRAMADA.'
    transaccion([(SQL_LLEGADA, (datetime.now().time(), codigo))])
    return True, 'Llegada registrada a las ' + datetime.now().strftime('%H:%M') + '.'


def maximo_turno(fecha):
    # HU10 - Último número de turno del día (0 si nadie ha llegado sin cita).
    return consultar(SQL_MAX_TURNO, (fecha,))[0]['ultimo']


def asignar_turno(id_paciente, id_medico, codigo_tipo):
    # HU10 - Paciente que llega sin cita: EN_CURSO con hora actual y turno +1.
    paciente = pacientes.obtener(id_paciente)
    if paciente is None:
        return False, 'El paciente no existe. Registrelo primero.'
    tipo = catalogos.obtener_tipo(codigo_tipo)
    if tipo is None:
        return False, 'El tipo de consulta no existe.'
    ahora = datetime.now()
    error = validar_fecha_hora(ahora.date(), ahora.time(), id_medico,
                               tipo['duracion_minutos'])
    if error:
        return False, error
    turno = int(maximo_turno(ahora.date())) + 1
    descuento = convenios.descuento_vigente(id_paciente, codigo_tipo, ahora.date())
    fila = (ahora.date(), ahora.time(), 'EN_CURSO', turno, ahora.time(),
            descuento, tipo['costo'], id_paciente, id_medico, codigo_tipo)
    resultados = transaccion([(SQL_INSERCION, fila)])
    return True, 'Turno ' + str(turno) + ' asignado (cita ' + str(resultados[0][0]) + ').'


def citas_en_curso():
    # HU11/HU12 - Citas en curso con nombres para las pantallas.
    nombres_p = _nombre_paciente()
    nombres_m = _nombre_medico()
    filas = []
    for cita in consultar(SQL_EN_CURSO):
        filas.append(dict(cita,
                          paciente=nombres_p.get(cita['id_paciente'], ''),
                          medico=nombres_m.get(cita['id_medico'], '')))
    return filas


def citas_de_paciente(id_paciente, desde, hasta, estado):
    # HU19 - Historial de citas del paciente con filtros opcionales.
    # Los filtros vacíos se pasan como '' (patrón fijo, sin SQL dinámico).
    fechas_desde = desde.isoformat() if desde else ''
    fechas_hasta = hasta.isoformat() if hasta else ''
    relleno = date.max
    filas = consultar(SQL_CITAS_DE_PACIENTE,
                      (id_paciente, fechas_desde, desde or relleno,
                       fechas_hasta, hasta or relleno, estado, estado))
    nombres_m = _nombre_medico()
    return [dict(f, medico=nombres_m.get(f['id_medico'], '')) for f in filas]


def nombres_de_pacientes():
    # Apoyo de pantallas (mapa completo de nombres).
    return _nombre_paciente()
