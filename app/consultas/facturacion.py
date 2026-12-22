# HU11 a HU13 - Cargos de servicios, factura y deudas.
# El valor de la consulta y el total de la factura se calculan EN SQL (no se
# guardan). Facturar son 3 operaciones simples dentro de UNA transacción.
from datetime import date, datetime

from . import consultar, transaccion

from consultas import catalogos, citas


# HU11 (agregar_cargo) - Máximo consecutivo de cargos de la consulta (+1).
SQL_MAX_CONSECUTIVO = """
    SELECT COALESCE(MAX(consecutivo), 0) AS ultimo
    FROM cargo
    WHERE codigo_consulta = %s
"""

# HU11 (agregar_cargo) - Inserta el cargo con precio histórico del servicio.
SQL_INSERTAR_CARGO = """
    INSERT INTO cargo (codigo_consulta, consecutivo, codigo_servicio,
                       fecha_hora, cantidad, precio_unitario)
    VALUES (%s, %s, %s, %s, %s, %s)
"""

# HU11/HU12 (detalle_cargos) - Cargos de la consulta con nombre del servicio.
SQL_CARGOS = """
    SELECT ca.consecutivo, s.nombre AS servicio, ca.cantidad, ca.precio_unitario
    FROM cargo ca
    JOIN servicio s ON s.codigo = ca.codigo_servicio
    WHERE ca.codigo_consulta = %s
    ORDER BY ca.consecutivo
"""

# HU12 (detalle) - Cita + valor_consulta y total calculados.
# Suposición (regla del informe): costo_aplicado es la tarifa base y
# descuento_aplicado un % de 0 a 100, así valor = costo_aplicado*(1-descuento/100).
# total = valor de la consulta + suma de los subtotales de los cargos.
SQL_DETALLE = """
    SELECT c.codigo_consulta, c.fecha, c.hora, c.estado, c.numero_turno, c.hora_llegada,
           c.descuento_aplicado, c.costo_aplicado, c.id_paciente, c.id_medico, c.codigo_tipo,
           ROUND(c.costo_aplicado * (1 - c.descuento_aplicado / 100), 2) AS valor_consulta,
           ROUND(c.costo_aplicado * (1 - c.descuento_aplicado / 100), 2)
             + COALESCE((SELECT SUM(ca.cantidad * ca.precio_unitario)
                         FROM cargo ca
                         WHERE ca.codigo_consulta = c.codigo_consulta), 0) AS total
    FROM consulta c
    WHERE c.codigo_consulta = %s
"""

# HU11/HU12 (validaciones) - Consulta si ya tiene factura (no admite más cargos).
SQL_TIENE_FACTURA = """
    SELECT numero
    FROM factura
    WHERE codigo_consulta = %s
"""

# HU12 (facturar) - Crea la factura de hoy; RETURNING entrega el número.
SQL_INSERTAR_FACTURA = """
    INSERT INTO factura (codigo_consulta, fecha)
    VALUES (%s, %s)
    RETURNING numero
"""

# HU12 (facturar) - La consulta atendida queda FINALIZADA.
SQL_FINALIZAR = """
    UPDATE consulta
    SET estado = 'FINALIZADA'
    WHERE codigo_consulta = %s
"""

# HU13 (facturar) - Si pagó de menos, nace la deuda PENDIENTE por la diferencia.
# INSERT ... SELECT copia el número de la factura recién creada en la transacción;
# el último parámetro repetido actúa de condición: si valor es 0 no se inserta.
SQL_INSERTAR_DEUDA = """
    INSERT INTO deuda (numero_factura, fecha_registro, valor, estado)
    SELECT f.numero, %s, %s, 'PENDIENTE'
    FROM factura f
    WHERE f.codigo_consulta = %s AND %s > 0
"""

# HU13 (deudas_pendientes) - Deudas pendientes con el paciente (deuda->factura->cita).
SQL_DEUDAS_PENDIENTES = """
    SELECT d.numero_factura, d.fecha_registro, d.valor, f.fecha AS fecha_factura,
           c.id_paciente, p.nombres || ' ' || p.apellidos AS paciente
    FROM deuda d
    JOIN factura f ON f.numero = d.numero_factura
    JOIN consulta c ON c.codigo_consulta = f.codigo_consulta
    JOIN paciente p ON p.identificacion = c.id_paciente
    WHERE d.estado = 'PENDIENTE' AND (%s = '' OR c.id_paciente LIKE %s)
    ORDER BY d.fecha_registro
"""

# HU13 (deudas_de_paciente) - Todas las deudas de un paciente (con su estado).
SQL_DEUDAS_PACIENTE = """
    SELECT d.numero_factura, d.fecha_registro, d.valor, d.estado
    FROM deuda d
    JOIN factura f ON f.numero = d.numero_factura
    JOIN consulta c ON c.codigo_consulta = f.codigo_consulta
    WHERE c.id_paciente = %s
    ORDER BY d.fecha_registro
"""

# HU13 (marcar_pagada) - La deuda pasa a PAGADA.
SQL_MARCAR_PAGADA = """
    UPDATE deuda
    SET estado = 'PAGADA'
    WHERE numero_factura = %s AND estado = 'PENDIENTE'
"""


def agregar_cargo(codigo_consulta, codigo_servicio, cantidad):
    """HU11 - Carga un servicio adicional a una cita EN_CURSO sin facturar."""
    cita = citas.obtener(codigo_consulta)
    if cita is None:
        return False, 'La cita no existe.'
    if cita['estado'] != 'EN_CURSO':
        return False, 'Solo se cargan servicios a consultas EN CURSO.'
    if consultar(SQL_TIENE_FACTURA, (codigo_consulta,)):
        return False, 'No se admiten cargos: la consulta ya tiene factura.'
    if cantidad <= 0:
        return False, 'La cantidad debe ser mayor que cero.'
    servicio = catalogos.obtener_servicio(codigo_servicio)
    if servicio is None:
        return False, 'El servicio no existe.'
    ultimo = consultar(SQL_MAX_CONSECUTIVO, (codigo_consulta,))[0]['ultimo']
    fila = (codigo_consulta, int(ultimo) + 1, codigo_servicio,
            datetime.now(), cantidad, servicio['costo'])
    transaccion([(SQL_INSERTAR_CARGO, fila)])
    return True, 'Servicio ' + servicio['nombre'] + ' cargado (consecutivo ' + str(int(ultimo) + 1) + ').'


def detalle(codigo_consulta):
    """HU12 - Detalle con valor_consulta y total calculados en SQL (no se guardan)."""
    filas = consultar(SQL_DETALLE, (codigo_consulta,))
    if not filas:
        return None
    cita = filas[0]
    return {'cita': dict(cita), 'cargos': consultar(SQL_CARGOS, (codigo_consulta,)),
            'valor_consulta': cita['valor_consulta'], 'total': cita['total']}


def facturar(codigo_consulta, valor_pagado):
    """HU12+HU13 - Una transacción: factura, consulta FINALIZADA y deuda si pagó de menos."""
    cita = citas.obtener(codigo_consulta)
    if cita is None:
        return False, 'La cita no existe.'
    if cita['estado'] != 'EN_CURSO':
        return False, 'Solo se factura una consulta EN CURSO.'
    if consultar(SQL_TIENE_FACTURA, (codigo_consulta,)):
        return False, 'Esa consulta ya tiene factura (una sola por consulta).'
    if valor_pagado < 0:
        return False, 'El valor pagado no puede ser negativo.'
    datos = detalle(codigo_consulta)
    if valor_pagado > datos['total']:
        return False, 'El valor pagado no puede superar el total de la factura.'
    diferencia = datos['total'] - valor_pagado
    hoy = date.today()
    resultados = transaccion([
        (SQL_INSERTAR_FACTURA, (codigo_consulta, hoy)),
        (SQL_FINALIZAR, (codigo_consulta,)),
        (SQL_INSERTAR_DEUDA, (hoy, diferencia, codigo_consulta, diferencia)),
    ])
    numero = resultados[0][0]
    mensaje = 'Factura ' + str(numero) + ' generada por ' + str(datos['total']) + '.'
    if diferencia > 0:
        mensaje = mensaje + ' Queda deuda pendiente de ' + str(diferencia) + '.'
    return True, mensaje


def deudas_pendientes(texto=''):
    """HU13 - Deudas pendientes con el nombre del paciente (JOIN en SQL)."""
    return consultar(SQL_DEUDAS_PENDIENTES, (texto, '%' + texto + '%'))


def deudas_de_paciente(id_paciente):
    """HU13 - Deudas (pendientes y pagadas) de un paciente."""
    return consultar(SQL_DEUDAS_PACIENTE, (id_paciente,))


def marcar_pagada(numero_factura):
    """HU13 - Cambia la deuda a PAGADA."""
    transaccion([(SQL_MARCAR_PAGADA, (numero_factura,))])
    return True, 'Deuda de la factura ' + str(numero_factura) + ' marcada como pagada.'
