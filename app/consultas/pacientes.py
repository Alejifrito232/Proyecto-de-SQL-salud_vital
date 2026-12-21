# HU02 - Registro, actualización, listado y búsqueda de pacientes.
# El paciente guarda categoría; los datos extra viven en afiliado o
# paciente_convenio. La coherencia categoría <-> subtipo la valida la aplicación.
from datetime import date

from db import consultar, transaccion


# HU02 (listar_pacientes) - Lista pacientes; si hay texto, filtra por id o nombre.
SQL_LISTAR = """
    SELECT identificacion, nombres, apellidos, fecha_nacimiento, ciudad, categoria
    FROM paciente
    WHERE (%s = '' OR identificacion ILIKE %s OR nombres ILIKE %s OR apellidos ILIKE %s)
    ORDER BY apellidos, nombres
"""

# HU02 (obtener) - Trae un paciente por su identificación.
SQL_OBTENER = """
    SELECT identificacion, nombres, apellidos, fecha_nacimiento, calle, barrio,
           ciudad, categoria, id_codeudor
    FROM paciente
    WHERE identificacion = %s
"""

# HU02 (detalle) - Teléfonos de un paciente.
SQL_TELEFONOS = """
    SELECT telefono
    FROM paciente_telefono
    WHERE id_paciente = %s
    ORDER BY telefono
"""

# HU02 (detalle) - Datos de afiliado con el nombre de la aseguradora.
SQL_AFILIADO = """
    SELECT a.numero_afiliacion, s.codigo, s.nombre AS aseguradora
    FROM afiliado a
    JOIN aseguradora s ON s.codigo = a.codigo_aseguradora
    WHERE a.id_paciente = %s
"""

# HU02 (detalle) - Convenio del paciente con fechas de vigencia.
SQL_CONVENIO = """
    SELECT pc.codigo_convenio, pc.codigo_carnet, cv.fecha_inicio, cv.fecha_fin
    FROM paciente_convenio pc
    JOIN convenio cv ON cv.codigo = pc.codigo_convenio
    WHERE pc.id_paciente = %s
"""

# HU02 (guardar, paciente nuevo) - Inserta la fila principal del paciente.
SQL_INSERTAR = """
    INSERT INTO paciente (identificacion, nombres, apellidos, fecha_nacimiento,
                          calle, barrio, ciudad, categoria, id_codeudor)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# HU02 (guardar, paciente existente) - Actualiza los datos del paciente.
SQL_ACTUALIZAR = """
    UPDATE paciente
    SET nombres = %s, apellidos = %s, fecha_nacimiento = %s, calle = %s,
        barrio = %s, ciudad = %s, categoria = %s, id_codeudor = %s
    WHERE identificacion = %s
"""

# HU02 (guardar) - Limpia el subtipo anterior antes de insertar el nuevo.
SQL_BORRAR_AFILIADO = """
    DELETE FROM afiliado
    WHERE id_paciente = %s
"""

# HU02 (guardar) - Limpia el convenio anterior si el paciente cambia de categoría.
SQL_BORRAR_CONVENIO = """
    DELETE FROM paciente_convenio
    WHERE id_paciente = %s
"""

# HU02 (guardar) - Inserta el teléfono en la tabla de varios valores.
SQL_INSERTAR_TELEFONO = """
    INSERT INTO paciente_telefono (id_paciente, telefono)
    VALUES (%s, %s)
"""

# HU02 (guardar) - Limpia los teléfonos anteriores para volver a guardarlos.
SQL_BORRAR_TELEFONOS = """
    DELETE FROM paciente_telefono
    WHERE id_paciente = %s
"""

# HU02 (guardar) - Subtipo AFILIADO: seguro y número de afiliación.
SQL_INSERTAR_AFILIADO = """
    INSERT INTO afiliado (id_paciente, codigo_aseguradora, numero_afiliacion)
    VALUES (%s, %s, %s)
"""

# HU02 (guardar) - Subtipo CONVENIO: convenio y número de carnet.
SQL_INSERTAR_CONVENIO = """
    INSERT INTO paciente_convenio (id_paciente, codigo_convenio, codigo_carnet)
    VALUES (%s, %s, %s)
"""

# HU02 (eliminar) - Borra la fila principal del paciente. Antes se borran sus
# teléfonos y su subtipo; si tiene consultas o es codeudor de otro paciente,
# la llave foránea lo impide (ForeignKeyViolation) y no se borra nada.
SQL_ELIMINAR = """
    DELETE FROM paciente
    WHERE identificacion = %s
"""

# HU02 (formulario) - Catálogo de aseguradoras para el combo.
SQL_LISTA_ASEGURADORAS = """
    SELECT codigo, nombre
    FROM aseguradora
    ORDER BY nombre
"""

# HU02 (formulario) - Convenios disponibles para el combo, con su empresa.
SQL_LISTA_CONVENIOS = """
    SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nombre AS empresa
    FROM convenio cv
    JOIN empresa e ON e.nit = cv.nit_empresa
    ORDER BY cv.codigo
"""

CATEGORIAS = ('AFILIADO', 'PARTICULAR', 'CONVENIO')


def listar_pacientes(texto=''):
    # HU02 - Búsqueda por identificación o por nombre (texto vacío = todos).
    patron = '%' + texto + '%'
    return consultar(SQL_LISTAR, (texto, patron, patron, patron))


def obtener(identificacion):
    # HU02 - Un paciente o None.
    filas = consultar(SQL_OBTENER, (identificacion,))
    return filas[0] if filas else None


def calcular_edad(fecha_nacimiento):
    # El informe define edad como calculada, no almacenada.
    hoy = date.today()
    anios = hoy.year - fecha_nacimiento.year
    if (hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day):
        anios -= 1
    return anios


def detalle(identificacion):
    # HU02 - Ficha completa: datos + edad + teléfonos + subtipo + codeudor.
    # Se usan varias consultas sencillas y se combinan en Python.
    paciente = obtener(identificacion)
    if paciente is None:
        return None
    datos = dict(paciente)
    datos['edad'] = calcular_edad(paciente['fecha_nacimiento'])
    datos['telefonos'] = [f['telefono'] for f in consultar(SQL_TELEFONOS, (identificacion,))]
    filas = consultar(SQL_AFILIADO, (identificacion,))
    datos['afiliado'] = filas[0] if filas else None
    filas = consultar(SQL_CONVENIO, (identificacion,))
    datos['convenio'] = filas[0] if filas else None
    datos['codeudor'] = ''
    if paciente['id_codeudor']:
        codeudor = obtener(paciente['id_codeudor'])
        if codeudor:
            datos['codeudor'] = codeudor['nombres'] + ' ' + codeudor['apellidos']
    return datos


def aseguradoras():
    # HU02 - Opciones del combo de aseguradoras.
    return consultar(SQL_LISTA_ASEGURADORAS)


def convenios():
    # HU02 - Opciones del combo de convenios.
    return consultar(SQL_LISTA_CONVENIOS)


def validar(datos):
    # HU02 - Validaciones de la aplicación (categoría y coherencia con el subtipo).
    if not datos['identificacion'] or not datos['nombres'] or not datos['apellidos']:
        return 'Identificación, nombres y apellidos son obligatorios.'
    if not datos['fecha_nacimiento']:
        return 'La fecha de nacimiento es obligatoria.'
    if not datos['calle'] or not datos['barrio'] or not datos['ciudad']:
        return 'Dirección completa obligatoria (calle, barrio y ciudad).'
    if datos['categoria'] not in CATEGORIAS:
        return 'La categoría debe ser AFILIADO, PARTICULAR o CONVENIO.'
    if datos['categoria'] == 'AFILIADO' and (not datos['codigo_aseguradora'] or not datos['numero_afiliacion']):
        return 'Un paciente AFILIADO debe traer aseguradora y número de afiliación.'
    if datos['categoria'] == 'CONVENIO' and (not datos['codigo_convenio'] or not datos['codigo_carnet']):
        return 'Un paciente CONVENIO debe traer convenio y número de carnet.'
    if datos['id_codeudor'] == datos['identificacion']:
        return 'El codeudor no puede ser el mismo paciente.'
    return ''


def guardar(datos, telefonos, es_nuevo):
    # HU02 - Guarda paciente + subtipo + teléfonos en UNA transacción.
    # Si la identificación se repite, la base lanza UniqueViolation.
    error = validar(datos)
    if error:
        return False, error
    fila = (datos['identificacion'], datos['nombres'], datos['apellidos'],
            datos['fecha_nacimiento'], datos['calle'], datos['barrio'],
            datos['ciudad'], datos['categoria'], datos['id_codeudor'] or None)
    if es_nuevo:
        operaciones = [(SQL_INSERTAR, fila)]
    else:
        operaciones = [(SQL_ACTUALIZAR, fila),
                       (SQL_BORRAR_AFILIADO, (datos['identificacion'],)),
                       (SQL_BORRAR_CONVENIO, (datos['identificacion'],)),
                       (SQL_BORRAR_TELEFONOS, (datos['identificacion'],))]
    if datos['categoria'] == 'AFILIADO':
        operaciones.append((SQL_INSERTAR_AFILIADO,
                            (datos['identificacion'], datos['codigo_aseguradora'],
                             datos['numero_afiliacion'])))
    elif datos['categoria'] == 'CONVENIO':
        operaciones.append((SQL_INSERTAR_CONVENIO,
                            (datos['identificacion'], datos['codigo_convenio'],
                             datos['codigo_carnet'])))
    for telefono in telefonos:
        operaciones.append((SQL_INSERTAR_TELEFONO, (datos['identificacion'], telefono)))
    transaccion(operaciones)
    return True, 'Paciente guardado correctamente.'


def eliminar(identificacion):
    # HU02 - Elimina al paciente en UNA transacción: teléfonos, subtipo y
    # paciente. Si tiene citas o es codeudor, la base lanza ForeignKeyViolation,
    # se hace rollback y la aplicación muestra "hay registros en uso".
    transaccion([(SQL_BORRAR_TELEFONOS, (identificacion,)),
                 (SQL_BORRAR_AFILIADO, (identificacion,)),
                 (SQL_BORRAR_CONVENIO, (identificacion,)),
                 (SQL_ELIMINAR, (identificacion,))])
    return True, 'Paciente eliminado.'
