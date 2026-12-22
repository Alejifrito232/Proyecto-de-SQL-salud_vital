# HU16 - Gestión de médicos: datos, teléfonos, especialidades y horarios.
# Reglas validadas en la aplicación (así lo define el informe):
# al menos una especialidad y franjas horarias que no se crucen.
from db import consultar, transaccion


# HU16 (listar) - Listado de médicos.
SQL_LISTAR = """
    SELECT identificacion, nombres, apellidos, registro_medico
    FROM medico
    ORDER BY apellidos, nombres
"""

# HU16 (obtener) - Un médico por identificación.
SQL_OBTENER = """
    SELECT identificacion, nombres, apellidos, registro_medico
    FROM medico
    WHERE identificacion = %s
"""

# HU16 (detalle) - Especialidades asignadas al médico.
SQL_ESPECIALIDADES_DE = """
    SELECT me.codigo_especialidad, e.nombre
    FROM medico_especialidad me
    JOIN especialidad e ON e.codigo = me.codigo_especialidad
    WHERE me.id_medico = %s
    ORDER BY e.nombre
"""

# HU16 (detalle) - Teléfonos del médico.
SQL_TELEFONOS_DE = """
    SELECT telefono
    FROM medico_telefono
    WHERE id_medico = %s
    ORDER BY telefono
"""

# HU16 (detalle) - Franjas de horario del médico.
SQL_FRANJAS_DE = """
    SELECT consecutivo, dia, hora_inicio, hora_fin
    FROM horario
    WHERE id_medico = %s
    ORDER BY dia, hora_inicio
"""

# HU16 (guardar) - Alta del médico.
SQL_INSERTAR = """
    INSERT INTO medico (identificacion, nombres, apellidos, registro_medico)
    VALUES (%s, %s, %s, %s)
"""

# HU16 (guardar) - Cambio de datos del médico.
SQL_ACTUALIZAR = """
    UPDATE medico
    SET nombres = %s, apellidos = %s, registro_medico = %s
    WHERE identificacion = %s
"""

# HU16 (guardar) - Reemplazo de especialidades y teléfonos: borrar, volver a insertar.
SQL_BORRAR_ESPECIALIDADES = """
    DELETE FROM medico_especialidad
    WHERE id_medico = %s
"""

# HU16 (guardar) - Teléfono del médico.
SQL_INSERTAR_TELEFONO = """
    INSERT INTO medico_telefono (id_medico, telefono)
    VALUES (%s, %s)
"""

# HU16 (guardar) - Borrar teléfonos anteriores del médico.
SQL_BORRAR_TELEFONOS = """
    DELETE FROM medico_telefono
    WHERE id_medico = %s
"""

# HU16 (guardar) - Una especialidad asignada.
SQL_INSERTAR_ESPECIALIDAD = """
    INSERT INTO medico_especialidad (id_medico, codigo_especialidad)
    VALUES (%s, %s)
"""

# HU16 (eliminar) - Se borran primero los "hijos" (horario, teléfonos, especialidades).
SQL_BORRAR_ESPECIALIDADES_POR_ID = """
    DELETE FROM medico_especialidad
    WHERE id_medico = %s
"""

# HU16 (eliminar) - Borrar las franjas del médico.
SQL_BORRAR_HORARIOS = """
    DELETE FROM horario
    WHERE id_medico = %s
"""

# HU16 (eliminar) - Falla si el médico tiene consultas (llave foránea).
SQL_ELIMINAR = """
    DELETE FROM medico
    WHERE identificacion = %s
"""

# HU16 (agregar_franja) - Devuelve fila si la franja nueva se cruza con alguna
# existente del mismo día (cruce = ini1 < fin2 y ini2 < fin1).
SQL_FRANJA_CRUZADA = """
    SELECT 1
    FROM horario
    WHERE id_medico = %s AND dia = %s
      AND hora_inicio < %s AND %s < hora_fin
    LIMIT 1
"""

# HU16 (agregar_franja) - Inserta la franja con consecutivo = máximo del médico
# + 1 (subconsulta dentro del INSERT); RETURNING lo devuelve.
SQL_INSERTAR_FRANJA = """
    INSERT INTO horario (id_medico, consecutivo, dia, hora_inicio, hora_fin)
    SELECT %s, COALESCE(MAX(consecutivo), 0) + 1, %s, %s, %s
    FROM horario
    WHERE id_medico = %s
    RETURNING consecutivo
"""

# HU16 (eliminar_franja) - Quita una franja concreta.
SQL_ELIMINAR_FRANJA = """
    DELETE FROM horario
    WHERE id_medico = %s AND consecutivo = %s
"""


def listar():
    # HU16 - Listado base de médicos.
    return consultar(SQL_LISTAR)


def obtener(identificacion):
    # HU16 - Un médico o None.
    filas = consultar(SQL_OBTENER, (identificacion,))
    return filas[0] if filas else None


def detalle(identificacion):
    # HU16 - Médico con sus especialidades, teléfonos y franjas.
    medico = obtener(identificacion)
    if medico is None:
        return None
    datos = dict(medico)
    datos['especialidades'] = consultar(SQL_ESPECIALIDADES_DE, (identificacion,))
    datos['telefonos'] = [f['telefono'] for f in consultar(SQL_TELEFONOS_DE, (identificacion,))]
    datos['franjas'] = consultar(SQL_FRANJAS_DE, (identificacion,))
    return datos


def guardar(datos, especialidades, telefonos, es_nuevo):
    # HU16 - Alta o actualización en UNA transacción.
    if not datos['identificacion'] or not datos['nombres'] or not datos['apellidos']:
        return False, 'Identificación, nombres y apellidos son obligatorios.'
    if not datos['registro_medico']:
        return False, 'El registro médico es obligatorio.'
    if len(especialidades) < 1:
        return False, 'Cada médico debe tener al menos una especialidad.'
    operaciones = []
    fila = (datos['nombres'], datos['apellidos'], datos['registro_medico'])
    if es_nuevo:
        operaciones.append((SQL_INSERTAR,
                            (datos['identificacion'],) + fila))
    else:
        operaciones.append((SQL_ACTUALIZAR, fila + (datos['identificacion'],)))
        operaciones.append((SQL_BORRAR_ESPECIALIDADES, (datos['identificacion'],)))
        operaciones.append((SQL_BORRAR_TELEFONOS, (datos['identificacion'],)))
    for especialidad in especialidades:
        operaciones.append((SQL_INSERTAR_ESPECIALIDAD,
                            (datos['identificacion'], especialidad)))
    for telefono in telefonos:
        operaciones.append((SQL_INSERTAR_TELEFONO, (datos['identificacion'], telefono)))
    transaccion(operaciones)
    return True, 'Médico guardado correctamente.'


def agregar_franja(id_medico, dia, hora_inicio, hora_fin):
    # HU16 - Rechaza el cruce con un SELECT de validación y luego inserta.
    if dia < 1 or dia > 7:
        return False, 'El día debe ser un número entre 1 (lunes) y 7 (domingo).'
    if not hora_inicio or not hora_fin:
        return False, 'Indique la hora de inicio y la de fin (HH:MM).'
    if hora_fin <= hora_inicio:
        return False, 'La hora de fin debe ser mayor que la de inicio.'
    if consultar(SQL_FRANJA_CRUZADA, (id_medico, dia, hora_fin, hora_inicio)):
        return False, 'La franja se cruza con otra del mismo médico.'
    consecutivo = transaccion([(SQL_INSERTAR_FRANJA,
                                (id_medico, dia, hora_inicio, hora_fin, id_medico))])[0][0]
    return True, 'Franja agregada (consecutivo ' + str(consecutivo) + ').'


def eliminar_franja(id_medico, consecutivo):
    # HU16 - Quita una franja horaria del médico.
    transaccion([(SQL_ELIMINAR_FRANJA, (id_medico, consecutivo))])
    return True, 'Franja eliminada.'


def eliminar(identificacion):
    # HU16 - Elimina al médico y sus datos propios. Si tiene consultas,
    # la base lanza ForeignKeyViolation y sale el mensaje de "está en uso".
    transaccion([(SQL_BORRAR_HORARIOS, (identificacion,)),
                 (SQL_BORRAR_TELEFONOS, (identificacion,)),
                 (SQL_BORRAR_ESPECIALIDADES_POR_ID, (identificacion,)),
                 (SQL_ELIMINAR, (identificacion,))])
    return True, 'Médico eliminado.'
