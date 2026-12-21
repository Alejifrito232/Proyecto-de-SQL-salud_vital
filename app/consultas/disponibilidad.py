# HU03 - Médicos disponibles por especialidad, fecha y hora.
# Estrategia simple (3 consultas cortas) + cruce de horarios en Python:
#  1) los médicos de la especialidad, 2) las franjas del día pedido,
#  3) las citas ocupadas de ese día. Ninguna consulta hace cruces de tiempo.
from datetime import datetime, timedelta

from db import consultar


# HU03 (medicos_disponibles) - Médicos con la especialidad pedida
# (texto vacío = todas las especialidades).
SQL_MEDICOS = """
    SELECT m.identificacion, m.nombres, m.apellidos, me.codigo_especialidad
    FROM medico m
    JOIN medico_especialidad me ON me.id_medico = m.identificacion
    WHERE (%s = '' OR me.codigo_especialidad = %s)
    ORDER BY m.apellidos, m.nombres
"""

# HU03 (medicos_disponibles) - Franjas de trabajo del día de la semana pedido
# (1 = lunes ... 7 = domingo).
SQL_FRANJAS_DIA = """
    SELECT id_medico, hora_inicio, hora_fin
    FROM horario
    WHERE dia = %s
    ORDER BY id_medico, hora_inicio
"""

# HU03 (medicos_disponibles) - Citas que bloquean al médico en una fecha
# (canceladas y finalizadas no bloquean, tal como define el informe).
SQL_CITAS_DIA = """
    SELECT c.id_medico, c.hora, t.duracion_minutos
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    WHERE c.fecha = %s AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO')
"""


def _junta_nombre(fila):
    return fila['nombres'] + ' ' + fila['apellidos']


def medicos_disponibles(codigo_especialidad, fecha, hora, duracion_minutos=60):
    # HU03 - Devuelve la lista de médicos libres en esa fecha/hora.
    # Un médico está libre si tiene una franja del día que cubra toda la
    # cita y ninguna cita ocupada se cruze con ese horario.
    dia = fecha.isoweekday()
    inicio = datetime.combine(fecha, hora)
    fin = inicio + timedelta(minutes=duracion_minutos)
    medicos = {}
    for fila in consultar(SQL_MEDICOS, (codigo_especialidad, codigo_especialidad)):
        dato = medicos.setdefault(fila['identificacion'],
                                  dict(fila, especialidades=[]))
        dato['especialidades'].append(fila['codigo_especialidad'])
    franjas = {}
    for fila in consultar(SQL_FRANJAS_DIA, (dia,)):
        franjas.setdefault(fila['id_medico'], []).append(
            (datetime.combine(fecha, fila['hora_inicio']),
             datetime.combine(fecha, fila['hora_fin'])))
    ocupadas = {}
    for fila in consultar(SQL_CITAS_DIA, (fecha,)):
        cita_ini = datetime.combine(fecha, fila['hora'])
        cita_fin = cita_ini + timedelta(minutes=int(fila['duracion_minutos']))
        ocupadas.setdefault(fila['id_medico'], []).append((cita_ini, cita_fin))
    disponibles = []
    for clave, medico in medicos.items():
        cubre = any(f_ini <= inicio and fin <= f_fin for f_ini, f_fin in franjas.get(clave, []))
        if not cubre:
            continue
        choca = any(max(inicio, o_ini) < min(fin, o_fin) for o_ini, o_fin in ocupadas.get(clave, []))
        if not choca:
            disponibles.append(medico)
    return disponibles
