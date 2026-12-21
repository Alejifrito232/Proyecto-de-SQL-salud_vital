# HU05 y HU15 - Convenios: vigencia, descuentos por tipo y beneficios.
# Aquí también vive descuento_vigente(), que usan HU06, HU07 y HU10.
from decimal import Decimal

from db import consultar, transaccion


# HU05 (buscar) - Convenios con su empresa; filtro opcional por código o nombre.
SQL_BUSCAR = """
    SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nit, e.nombre AS empresa
    FROM convenio cv
    JOIN empresa e ON e.nit = cv.nit_empresa
    WHERE (%s = '' OR cv.codigo ILIKE %s OR e.nombre ILIKE %s)
    ORDER BY cv.codigo
"""

# HU05 (detalle) - Un convenio con el nombre de su empresa.
SQL_DETALLE = """
    SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nit, e.nombre AS empresa
    FROM convenio cv
    JOIN empresa e ON e.nit = cv.nit_empresa
    WHERE cv.codigo = %s
"""

# HU05 (detalle) - Descuentos del convenio con el nombre del tipo de consulta.
SQL_DESCUENTOS = """
    SELECT dc.codigo_tipo, t.nombre AS tipo, dc.porcentaje
    FROM descuento_convenio dc
    JOIN tipo_consulta t ON t.codigo = dc.codigo_tipo
    WHERE dc.codigo_convenio = %s
    ORDER BY t.nombre
"""

# HU05 (detalle) - Beneficios pactados del convenio.
SQL_BENEFICIOS = """
    SELECT beneficio
    FROM convenio_beneficio
    WHERE codigo_convenio = %s
    ORDER BY beneficio
"""

# HU06/HU07/HU10 (descuento_vigente) - Porcentaje aplicable al paciente por el
# tipo pedido, solo si tiene convenio y este está vigente en esa fecha.
SQL_DESCUENTO_VIGENTE = """
    SELECT dc.porcentaje
    FROM paciente_convenio pc
    JOIN convenio cv ON cv.codigo = pc.codigo_convenio
    JOIN descuento_convenio dc ON dc.codigo_convenio = pc.codigo_convenio
    WHERE pc.id_paciente = %s
      AND dc.codigo_tipo = %s
      AND cv.fecha_inicio <= %s
      AND cv.fecha_fin >= %s
"""

# HU15 (crear_convenio) - Nuevo convenio de una empresa con sus fechas.
SQL_INSERTAR = """
    INSERT INTO convenio (codigo, nit_empresa, fecha_inicio, fecha_fin)
    VALUES (%s, %s, %s, %s)
"""

# HU15 (actualizar_fechas) - Renueva o corrige la vigencia del convenio.
SQL_ACTUALIZAR = """
    UPDATE convenio
    SET fecha_inicio = %s, fecha_fin = %s
    WHERE codigo = %s
"""

# HU15 (eliminar_convenio) - Falla si hay pacientes afiliados al convenio.
SQL_ELIMINAR = """
    DELETE FROM convenio
    WHERE codigo = %s
"""

# HU15 (agregar_descuento) - Descuento del convenio para un tipo de consulta.
SQL_INSERTAR_DESCUENTO = """
    INSERT INTO descuento_convenio (codigo_convenio, codigo_tipo, porcentaje)
    VALUES (%s, %s, %s)
"""

# HU15 (quitar_descuento) - Quita el descuento pactado.
SQL_ELIMINAR_DESCUENTO = """
    DELETE FROM descuento_convenio
    WHERE codigo_convenio = %s AND codigo_tipo = %s
"""

# HU15 (agregar_beneficio) - Beneficio nuevo del convenio.
SQL_INSERTAR_BENEFICIO = """
    INSERT INTO convenio_beneficio (codigo_convenio, beneficio)
    VALUES (%s, %s)
"""

# HU15 (quitar_beneficio) - Quita un beneficio.
SQL_ELIMINAR_BENEFICIO = """
    DELETE FROM convenio_beneficio
    WHERE codigo_convenio = %s AND beneficio = %s
"""

# HU15 (buscar_empresas) - Empresas para el combo de convenio nuevo.
SQL_EMPRESAS = """
    SELECT nit, nombre
    FROM empresa
    ORDER BY nombre
"""


def buscar(texto=''):
    # HU05 - Búsqueda por empresa o código de convenio (vacío = todos).
    patron = '%' + texto + '%'
    return consultar(SQL_BUSCAR, (texto, patron, patron))


def detalle(codigo):
    # HU05 - Convenio + descuentos + beneficios (3 consultas simples).
    filas = consultar(SQL_DETALLE, (codigo,))
    if not filas:
        return None
    datos = dict(filas[0])
    datos['descuentos'] = consultar(SQL_DESCUENTOS, (codigo,))
    datos['beneficios'] = consultar(SQL_BENEFICIOS, (codigo,))
    return datos


def descuento_vigente(id_paciente, codigo_tipo, fecha):
    # HU06/HU07/HU10 - Porcentaje del convenio vigente; 0 si no aplica.
    filas = consultar(SQL_DESCUENTO_VIGENTE, (id_paciente, codigo_tipo, fecha, fecha))
    return filas[0]['porcentaje'] if filas else 0


def empresas():
    # HU15 - Combo de empresas para crear un convenio.
    return consultar(SQL_EMPRESAS)


def calcular_costo_total(id_paciente, codigo_tipo, fecha):
    # HU06 - Valor base, descuento del convenio (si vigente) y total.
    # Combina en Python datos de catálogo con la consulta de descuento.
    from consultas import catalogos, pacientes
    paciente = pacientes.obtener(id_paciente)
    if paciente is None:
        return None, 'El paciente no existe.'
    tipo = catalogos.obtener_tipo(codigo_tipo)
    if tipo is None:
        return None, 'El tipo de consulta no existe.'
    descuento = descuento_vigente(id_paciente, codigo_tipo, fecha)
    base = Decimal(str(tipo['costo']))
    total = (base * (Decimal('100') - Decimal(str(descuento))) / Decimal('100')
             ).quantize(Decimal('0.01'))
    return {'paciente': paciente['nombres'] + ' ' + paciente['apellidos'],
            'categoria': paciente['categoria'],
            'tipo': tipo['nombre'], 'base': base,
            'descuento': descuento, 'total': total}, ''


def crear_convenio(codigo, nit, fecha_inicio, fecha_fin):
    # HU15 - Valida en Python que las fechas tengan sentido (el CHECK lo refuerza).
    if not codigo or not nit or not fecha_inicio or not fecha_fin:
        return False, 'Código, empresa y fechas del convenio son obligatorios.'
    if fecha_fin < fecha_inicio:
        return False, 'La fecha de fin no puede ser menor que la de inicio.'
    transaccion([(SQL_INSERTAR, (codigo, nit, fecha_inicio, fecha_fin))])
    return True, 'Convenio creado correctamente.'


def actualizar_fechas(codigo, fecha_inicio, fecha_fin):
    # HU15 - Renueva la vigencia del convenio.
    if not fecha_inicio or not fecha_fin:
        return False, 'Indique las dos fechas de la vigencia.'
    if fecha_fin < fecha_inicio:
        return False, 'La fecha de fin no puede ser menor que la de inicio.'
    transaccion([(SQL_ACTUALIZAR, (fecha_inicio, fecha_fin, codigo))])
    return True, 'Vigencia actualizada.'


def eliminar_convenio(codigo):
    # HU15 - Elimina el convenio; la base impide borrar si está en uso.
    transaccion([(SQL_ELIMINAR, (codigo,))])
    return True, 'Convenio eliminado.'


def agregar_descuento(codigo, tipo, porcentaje):
    # HU15 - El porcentaje debe estar entre 0 y 100 (regla del informe).
    if porcentaje < 0 or porcentaje > 100:
        return False, 'El descuento debe estar entre 0 y 100 por ciento.'
    transaccion([(SQL_INSERTAR_DESCUENTO, (codigo, tipo, porcentaje))])
    return True, 'Descuento guardado.'


def quitar_descuento(codigo, tipo):
    # HU15 - Quita un descuento pactado.
    transaccion([(SQL_ELIMINAR_DESCUENTO, (codigo, tipo))])
    return True, 'Descuento eliminado.'


def agregar_beneficio(codigo, beneficio):
    # HU15 - Agrega un beneficio pactado.
    if not beneficio:
        return False, 'Escriba el beneficio que desea agregar.'
    transaccion([(SQL_INSERTAR_BENEFICIO, (codigo, beneficio))])
    return True, 'Beneficio agregado.'


def quitar_beneficio(codigo, beneficio):
    # HU15 - Quita un beneficio pactado.
    transaccion([(SQL_ELIMINAR_BENEFICIO, (codigo, beneficio))])
    return True, 'Beneficio eliminado.'
