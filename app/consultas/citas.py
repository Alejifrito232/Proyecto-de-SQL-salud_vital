# HU07 a HU10 y HU19 - Citas: agendar, cancelar, llegada, turno sin cita,
# listado de citas de un paciente y listas de apoyo para las pantallas.
# Los nombres de paciente/médico se traen con JOIN en SQL; las validaciones de
# horario son SELECT cortos y Python solo decide según devuelvan filas o no.
from datetime import date, datetime, timedelta

from . import consultar, transaccion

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

# HU08 (citas_programadas) - Citas pendientes desde hoy, con nombres por JOIN.
SQL_PROGRAMADAS = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.id_paciente, c.id_medico,
           c.codigo_tipo, c.estado,
           p.nombres || ' ' || p.apellidos AS paciente,
           m.nombres || ' ' || m.apellidos AS medico
    FROM consulta c
    JOIN paciente p ON p.identificacion = c.id_paciente
    JOIN medico m ON m.identificacion = c.id_medico
    WHERE c.estado = 'PROGRAMADA' AND c.fecha >= %s
    ORDER BY c.fecha, c.hora
"""

# HU11/HU12 (citas_en_curso) - Citas en curso del día, con nombres por JOIN.
SQL_EN_CURSO = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.id_paciente, c.id_medico,
           c.codigo_tipo, c.numero_turno,
           p.nombres || ' ' || p.apellidos AS paciente,
           m.nombres || ' ' || m.apellidos AS medico
    FROM consulta c
    JOIN paciente p ON p.identificacion = c.id_paciente
    JOIN medico m ON m.identificacion = c.id_medico
    WHERE c.estado = 'EN_CURSO'
    ORDER BY c.codigo_consulta DESC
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

# HU09 (registrar_llegada) - Citas programadas de un paciente para hoy, con médico.
SQL_CITAS_PACIENTE_HOY = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.id_medico, t.nombre AS tipo,
           m.nombres || ' ' || m.apellidos AS medico
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    JOIN medico m ON m.identificacion = c.id_medico
    WHERE c.id_paciente = %s AND c.fecha = %s AND c.estado = 'PROGRAMADA'
    ORDER BY c.hora
"""

# HU10 (asignar_turno) - Último turno asignado en una fecha (para +1).
SQL_MAX_TURNO = """
    SELECT COALESCE(MAX(numero_turno), 0) AS ultimo
    FROM consulta
    WHERE fecha = %s
"""

# HU07/HU10 (validar_fecha_hora) - De una vez: cuántas franjas tiene el médico
# ese día y en cuántas cabe la cita [inicio, fin]. Así se distinguen los dos
# mensajes: total=0 -> no trabaja; caben=0 -> fuera de horario.
SQL_FRANJA_CABE = """
    SELECT COUNT(*) AS total,
           COALESCE(SUM(CASE WHEN hora_inicio <= %s AND %s <= hora_fin
                             THEN 1 ELSE 0 END), 0) AS caben
    FROM horario
    WHERE id_medico = %s AND dia = %s
"""

# HU07/HU10 (validar_fecha_hora) - Devuelve fila si alguna cita del médico se
# cruza con [inicio, fin] (cruce = inicio < fin_existente y inicio_existente < fin).
SQL_CITA_CRUZADA = """
    SELECT 1
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    WHERE c.id_medico = %s AND c.fecha = %s
      AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO')
      AND %s < c.hora + make_interval(mins => t.duracion_minutos)
      AND c.hora < %s
    LIMIT 1
"""

# HU16 (formulario de citas) - Combo de médicos.
SQL_LISTA_MEDICOS = """
    SELECT identificacion, nombres, apellidos
    FROM medico
    ORDER BY apellidos, nombres
"""

# HU19 (citas_de_paciente) - Historial con filtros opcionales de fecha y estado
# (patrón fijo "%s = '' OR ...", sin SQL dinámico) y nombre del médico por JOIN.
SQL_CITAS_DE_PACIENTE = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.estado, c.numero_turno,
           c.id_medico, t.nombre AS tipo,
           m.nombres || ' ' || m.apellidos AS medico
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    JOIN medico m ON m.identificacion = c.id_medico
    WHERE c.id_paciente = %s
      AND (%s = '' OR c.fecha >= %s)
      AND (%s = '' OR c.fecha <= %s)
      AND (%s = '' OR c.estado = %s)
    ORDER BY c.fecha DESC, c.hora DESC
"""

# Apoyo de pantallas - Id y nombre de todos los pacientes (mapa para las tablas).
SQL_MAPA_PACIENTES = """
    SELECT identificacion, nombres, apellidos
    FROM paciente
"""


def obtener(codigo):
    """Una cita por código o None."""
    filas = consultar(SQL_OBTENER, (codigo,))
    return filas[0] if filas else None


def tipos_de_cita():
    """Para los combos de las pantallas de citas."""
    return catalogos.costos_tipos()


def lista_medicos():
    """Para los combos de las pantallas de citas."""
    return consultar(SQL_LISTA_MEDICOS)


def validar_fecha_hora(fecha, hora, id_medico, duracion_minutos):
    """HU07/HU10 - '' si la hora cabe en una franja y no se cruza; si no, el motivo."""
    fin = (datetime.combine(fecha, hora) + timedelta(minutes=duracion_minutos)).time()
    franja = consultar(SQL_FRANJA_CABE, (hora, fin, id_medico, fecha.isoweekday()))[0]
    if franja['total'] == 0:
        return 'El médico no trabaja ese día.'
    if franja['caben'] == 0:
        return 'La hora pedida queda fuera del horario del médico.'
    if consultar(SQL_CITA_CRUZADA, (id_medico, fecha, hora, fin)):
        return 'El médico ya tiene otra cita a esa hora (se cruza).'
    return ''


def agendar(fecha, hora, id_paciente, id_medico, codigo_tipo):
    """HU07 - Agenda la cita en estado PROGRAMADA; rechaza cruces de horario."""
    if pacientes.obtener(id_paciente) is None:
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
    codigo = transaccion([(SQL_INSERCION, fila)])[0][0]
    return True, 'Cita ' + str(codigo) + ' agendada correctamente.'


def citas_programadas():
    """HU08 - Lista las citas pendientes desde hoy (nombres ya vienen del JOIN)."""
    return consultar(SQL_PROGRAMADAS, (date.today(),))


def cancelar(codigo):
    """HU08 - Cancela solo citas PROGRAMADA (nunca borra la fila)."""
    cita = obtener(codigo)
    if cita is None:
        return False, 'La cita no existe.'
    if cita['estado'] != 'PROGRAMADA':
        return False, 'Solo se puede cancelar una cita en estado PROGRAMADA.'
    transaccion([(SQL_CANCELAR, (codigo,))])
    return True, 'Cita cancelada. El horario del medico vuelve a estar libre.'


def citas_pendientes_de_hoy(id_paciente):
    """HU09 - Citas PROGRAMADA del paciente en la fecha de hoy."""
    return consultar(SQL_CITAS_PACIENTE_HOY, (id_paciente, date.today()))


def registrar_llegada(codigo):
    """HU09 - Registra la llegada: hora actual y estado EN_CURSO."""
    cita = obtener(codigo)
    if cita is None:
        return False, 'La cita no existe.'
    if cita['estado'] != 'PROGRAMADA':
        return False, 'Solo se registra la llegada de una cita PROGRAMADA.'
    transaccion([(SQL_LLEGADA, (datetime.now().time(), codigo))])
    return True, 'Llegada registrada a las ' + datetime.now().strftime('%H:%M') + '.'


def maximo_turno(fecha):
    """HU10 - Último número de turno del día (0 si nadie ha llegado sin cita)."""
    return consultar(SQL_MAX_TURNO, (fecha,))[0]['ultimo']


def asignar_turno(id_paciente, id_medico, codigo_tipo):
    """HU10 - Paciente que llega sin cita: EN_CURSO con hora actual y turno +1."""
    if pacientes.obtener(id_paciente) is None:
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
    codigo = transaccion([(SQL_INSERCION, fila)])[0][0]
    return True, 'Turno ' + str(turno) + ' asignado (cita ' + str(codigo) + ').'


def citas_en_curso():
    """HU11/HU12 - Citas en curso con nombres para las pantallas."""
    return consultar(SQL_EN_CURSO)


def citas_de_paciente(id_paciente, desde, hasta, estado):
    """HU19 - Historial de citas del paciente con filtros opcionales."""
    # Los filtros vacíos se pasan como '' (patrón fijo, sin SQL dinámico).
    relleno = date.max
    return consultar(SQL_CITAS_DE_PACIENTE,
                     (id_paciente,
                      desde.isoformat() if desde else '', desde or relleno,
                      hasta.isoformat() if hasta else '', hasta or relleno,
                      estado, estado))


def nombres_de_pacientes():
    """Mapa {identificacion: nombre completo} para mostrar en las tablas."""
    return {f['identificacion']: f['nombres'] + ' ' + f['apellidos']
            for f in consultar(SQL_MAPA_PACIENTES)}
