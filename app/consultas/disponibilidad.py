# HU03 - Médicos disponibles por especialidad, fecha y hora.
# Toda la lógica (franja que cubre la cita + ninguna cita que se cruce) vive en
# UNA consulta con EXISTS / NOT EXISTS; Python solo agrupa las especialidades.
from datetime import datetime, timedelta

from . import consultar


# HU03 (medicos_disponibles) - Médicos libres en esa fecha/hora.
# EXISTS: hay una franja del día que cubre [inicio, fin] de la cita.
# NOT EXISTS: ninguna cita PROGRAMADA/EN_CURSO se cruza con ese intervalo
# (cruce = la existente empieza antes de que termine la nueva y viceversa).
SQL_DISPONIBLES = """
    SELECT m.identificacion, m.nombres, m.apellidos, me.codigo_especialidad
    FROM medico m
    JOIN medico_especialidad me ON me.id_medico = m.identificacion
    WHERE (%s = '' OR me.codigo_especialidad = %s)
      AND EXISTS (
          SELECT 1
          FROM horario h
          WHERE h.id_medico = m.identificacion AND h.dia = %s
            AND h.hora_inicio <= %s AND %s <= h.hora_fin)
      AND NOT EXISTS (
          SELECT 1
          FROM consulta c
          JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
          WHERE c.id_medico = m.identificacion AND c.fecha = %s
            AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO')
            AND %s < c.hora + make_interval(mins => t.duracion_minutos)
            AND c.hora < %s)
    ORDER BY m.apellidos, m.nombres
"""


def medicos_disponibles(codigo_especialidad, fecha, hora, duracion_minutos=60):
    """HU03 - Devuelve los médicos libres en esa fecha/hora (con sus especialidades)."""
    fin = (datetime.combine(fecha, hora) + timedelta(minutes=duracion_minutos)).time()
    filas = consultar(SQL_DISPONIBLES, (
        codigo_especialidad, codigo_especialidad, fecha.isoweekday(),
        hora, fin, fecha, hora, fin))
    # La plantilla muestra las especialidades como lista; se agrupan por médico.
    libres = {}
    for fila in filas:
        dato = libres.setdefault(fila['identificacion'], dict(fila, especialidades=[]))
        dato['especialidades'].append(fila['codigo_especialidad'])
    return list(libres.values())
