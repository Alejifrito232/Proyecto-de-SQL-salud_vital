# HU18 a HU22 - Reportes del director. Todos con filtros opcionales con el
# patrón fijo (%s = '' OR ...) y cálculos de totales en Python.
from datetime import date, timedelta

from db import consultar


# HU18 (servicios_y_especialidades) - Catálogo de servicios con su costo.
SQL_SERVICIOS = """
    SELECT codigo, nombre, costo
    FROM servicio
    ORDER BY nombre
"""

# HU18 (servicios_y_especialidades) - Especialidades con sus médicos.
SQL_ESPECIALIDADES_MEDICOS = """
    SELECT e.codigo, e.nombre AS especialidad,
           m.identificacion, m.nombres, m.apellidos
    FROM especialidad e
    JOIN medico_especialidad me ON me.codigo_especialidad = e.codigo
    JOIN medico m ON m.identificacion = me.id_medico
    ORDER BY e.nombre, m.apellidos
"""

# HU20 (ingresos_del_mes) - Subtotal por servicio adicional, solo de
# consultas facturadas en el mes y año pedidos.
SQL_INGRESOS_MES = """
    SELECT s.codigo, s.nombre,
           SUM(ca.cantidad) AS unidades,
           SUM(ca.cantidad * ca.precio_unitario) AS subtotal
    FROM cargo ca
    JOIN factura f ON f.codigo_consulta = ca.codigo_consulta
    JOIN servicio s ON s.codigo = ca.codigo_servicio
    WHERE EXTRACT(MONTH FROM f.fecha) = %s AND EXTRACT(YEAR FROM f.fecha) = %s
    GROUP BY s.codigo, s.nombre
    ORDER BY subtotal DESC
"""

# HU21 (ocupacion) parte (a) - Minutos atendidos por médico en el periodo.
SQL_MINUTOS_ATENDIDOS = """
    SELECT c.id_medico, SUM(t.duracion_minutos) AS minutos
    FROM consulta c
    JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
    WHERE (c.estado = 'EN_CURSO' OR c.estado = 'FINALIZADA')
      AND c.fecha >= %s AND c.fecha <= %s
    GROUP BY c.id_medico
"""

# HU21 (ocupacion) parte (b) - Franjas de trabajo por médico y día de la semana.
# El filtro de especialidad usa un EXISTS sencillo: así un médico con dos
# especialidades no aparece repetido (no duplica sus franjas).
SQL_FRANJAS_MEDICOS = """
    SELECT m.identificacion, m.nombres, m.apellidos,
           h.dia, h.hora_inicio, h.hora_fin
    FROM medico m
    JOIN horario h ON h.id_medico = m.identificacion
    WHERE (%s = '' OR EXISTS (
        SELECT 1 FROM medico_especialidad me
        WHERE me.id_medico = m.identificacion AND me.codigo_especialidad = %s))
"""

# HU22 (top_servicios) - Servicios por cantidad pedida en el periodo.
SQL_TOP_SERVICIOS = """
    SELECT s.codigo, s.nombre, SUM(ca.cantidad) AS unidades
    FROM cargo ca
    JOIN consulta c ON c.codigo_consulta = ca.codigo_consulta
    JOIN servicio s ON s.codigo = ca.codigo_servicio
    WHERE (%s = '' OR c.fecha >= %s) AND (%s = '' OR c.fecha <= %s)
    GROUP BY s.codigo, s.nombre
    ORDER BY unidades DESC
    FETCH FIRST 10 ROWS ONLY
"""

# HU22 (tasa_cancelacion) parte 1 - Citas canceladas del periodo.
SQL_CANCELADAS = """
    SELECT COUNT(*) AS total
    FROM consulta
    WHERE estado = 'CANCELADA'
      AND (%s = '' OR fecha >= %s) AND (%s = '' OR fecha <= %s)
"""

# HU22 (tasa_cancelacion) parte 2 - Todas las citas del periodo.
SQL_TOTAL_CITAS = """
    SELECT COUNT(*) AS total
    FROM consulta
    WHERE (%s = '' OR fecha >= %s) AND (%s = '' OR fecha <= %s)
"""


def servicios_y_especialidades():
    # HU18 - Dos listados simples: servicios y especialidades con médicos.
    servicios = consultar(SQL_SERVICIOS)
    filas = consultar(SQL_ESPECIALIDADES_MEDICOS)
    agrupadas = {}
    for f in filas:
        grupo = agrupadas.setdefault(f['codigo'], {'nombre': f['especialidad'],
                                                   'medicos': []})
        grupo['medicos'].append(f['nombres'] + ' ' + f['apellidos'])
    return servicios, agrupadas


def ingresos_del_mes(mes, anio):
    # HU20 - Subtotales por servicio; el total del mes se suma en Python.
    filas = consultar(SQL_INGRESOS_MES, (mes, anio))
    total = sum(f['subtotal'] for f in filas)
    return filas, total


def ocupacion(desde, hasta, codigo_especialidad=''):
    # HU21 - Ocupación = horas atendidas / horas disponibles.
    # (a) minutos atendidos por consulta; (b) franjas horarias por otra;
    # (c) en Python se recorren los días del periodo y se calcula la división.
    atendidos = {f['id_medico']: int(f['minutos'])
                 for f in consultar(SQL_MINUTOS_ATENDIDOS, (desde, hasta))
                 if f['minutos']}
    franjas = consultar(SQL_FRANJAS_MEDICOS,
                        (codigo_especialidad, codigo_especialidad))
    medicos = {}
    for f in franjas:
        # setdefault crea la entrada solo la primera vez; así se acumulan
        # TODAS las franjas del médico y no solo la última.
        medico = medicos.setdefault(f['identificacion'], {
            'nombre': f['nombres'] + ' ' + f['apellidos'],
            'dias': [],
        })
        medico['dias'].append(f)
    resultado = []
    for identificacion, medico in medicos.items():
        disponibles = 0
        dia = desde
        while dia <= hasta:
            for f in medico['dias']:
                if f['dia'] == dia.isoweekday():
                    minutos = (f['hora_fin'].hour * 60 + f['hora_fin'].minute
                               - f['hora_inicio'].hour * 60 - f['hora_inicio'].minute)
                    disponibles += minutos
            dia = dia + timedelta(days=1)
        atendido = atendidos.get(identificacion, 0)
        porcentaje = (atendido * 100 / disponibles) if disponibles > 0 else 0
        resultado.append({'identificacion': identificacion,
                          'nombre': medico['nombre'],
                          'horas_atendidas': round(atendido / 60, 1),
                          'horas_disponibles': round(disponibles / 60, 1),
                          'porcentaje': round(porcentaje, 1)})
    resultado.sort(key=lambda fila: fila['porcentaje'], reverse=True)
    return resultado


def top_servicios(desde, hasta):
    # HU22 - Servicios más solicitados en el periodo (por cantidad).
    # Se pasa el texto para saber si el filtro está activo y la fecha real
    # (o un extremo) para la comparación; con texto '' el OR ignora el filtro.
    desde_texto = desde.isoformat() if desde else ''
    hasta_texto = hasta.isoformat() if hasta else ''
    return consultar(SQL_TOP_SERVICIOS,
                     (desde_texto, desde or date.min, hasta_texto, hasta or date.max))


def tasa_cancelacion(desde, hasta):
    # HU22 - Dos COUNT sencillos; la división se hace en Python.
    desde_texto = desde.isoformat() if desde else ''
    hasta_texto = hasta.isoformat() if hasta else ''
    canceladas = consultar(SQL_CANCELADAS,
                           (desde_texto, desde or date.min, hasta_texto, hasta or date.max))[0]['total']
    total = consultar(SQL_TOTAL_CITAS,
                      (desde_texto, desde or date.min, hasta_texto, hasta or date.max))[0]['total']
    tasa = (canceladas * 100 / total) if total > 0 else 0
    return canceladas, total, round(tasa, 1)
