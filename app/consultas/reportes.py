# HU18 a HU22 - Reportes del director. Los conteos, sumas y subtotales se hacen
# con GROUP BY / SUM / COUNT en SQL; Python solo agrupa nombres para la plantilla
# y recorre el calendario del periodo (lo que no es SQL básico).
from datetime import date, timedelta

from . import consultar


# HU18 (servicios_y_especialidades) - Catálogo de servicios con su costo.
SQL_SERVICIOS = """
    SELECT codigo, nombre, costo
    FROM servicio
    ORDER BY nombre
"""

# HU18 (servicios_y_especialidades) - Especialidades con sus médicos (fila por médico).
SQL_ESPECIALIDADES_MEDICOS = """
    SELECT e.codigo, e.nombre AS especialidad,
           m.identificacion, m.nombres, m.apellidos
    FROM especialidad e
    JOIN medico_especialidad me ON me.codigo_especialidad = e.codigo
    JOIN medico m ON m.identificacion = me.id_medico
    ORDER BY e.nombre, m.apellidos
"""

# HU20 (ingresos_del_mes) - Subtotal por servicio adicional del mes/año.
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

# HU20 (ingresos_del_mes) - Total del mes: la misma suma sin agrupar.
SQL_INGRESOS_TOTAL = """
    SELECT COALESCE(SUM(ca.cantidad * ca.precio_unitario), 0) AS total
    FROM cargo ca
    JOIN factura f ON f.codigo_consulta = ca.codigo_consulta
    WHERE EXTRACT(MONTH FROM f.fecha) = %s AND EXTRACT(YEAR FROM f.fecha) = %s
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

# HU21 (ocupacion) parte (b) - Franjas por médico y día. El EXISTS del filtro de
# especialidad evita duplicar al médico que tiene dos especialidades.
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

# HU22 (tasa_cancelacion) - De una vez: total de citas y canceladas del periodo.
SQL_TASA = """
    SELECT COUNT(*) AS total,
           COALESCE(SUM(CASE WHEN estado = 'CANCELADA' THEN 1 ELSE 0 END), 0) AS canceladas
    FROM consulta
    WHERE (%s = '' OR fecha >= %s) AND (%s = '' OR fecha <= %s)
"""


def servicios_y_especialidades():
    """HU18 - Servicios y especialidades con sus médicos (agrupadas en Python)."""
    servicios = consultar(SQL_SERVICIOS)
    agrupadas = {}
    for f in consultar(SQL_ESPECIALIDADES_MEDICOS):
        grupo = agrupadas.setdefault(f['codigo'], {'nombre': f['especialidad'], 'medicos': []})
        grupo['medicos'].append(f['nombres'] + ' ' + f['apellidos'])
    return servicios, agrupadas


def ingresos_del_mes(mes, anio):
    """HU20 - Subtotal por servicio y total del mes (ambos con SUM en SQL)."""
    filas = consultar(SQL_INGRESOS_MES, (mes, anio))
    total = consultar(SQL_INGRESOS_TOTAL, (mes, anio))[0]['total']
    return filas, total


def ocupacion(desde, hasta, codigo_especialidad=''):
    """HU21 - Ocupación = horas atendidas / horas disponibles del periodo."""
    atendidos = {f['id_medico']: int(f['minutos'])
                 for f in consultar(SQL_MINUTOS_ATENDIDOS, (desde, hasta)) if f['minutos']}
    # Cuántas veces cae cada día de la semana (1-7) dentro del periodo.
    dias_semana = {d: 0 for d in range(1, 8)}
    dia = desde
    while dia <= hasta:
        dias_semana[dia.isoweekday()] += 1
        dia += timedelta(days=1)
    # Minutos disponibles por médico = suma de sus franjas x veces que cae ese día.
    disponibles = {}
    for f in consultar(SQL_FRANJAS_MEDICOS, (codigo_especialidad, codigo_especialidad)):
        minutos = (f['hora_fin'].hour * 60 + f['hora_fin'].minute
                   - f['hora_inicio'].hour * 60 - f['hora_inicio'].minute)
        medico = disponibles.setdefault(f['identificacion'],
                                        {'nombre': f['nombres'] + ' ' + f['apellidos'], 'minutos': 0})
        medico['minutos'] += minutos * dias_semana[f['dia']]
    resultado = []
    for identificacion, medico in disponibles.items():
        atendido = atendidos.get(identificacion, 0)
        porcentaje = (atendido * 100 / medico['minutos']) if medico['minutos'] > 0 else 0
        resultado.append({'identificacion': identificacion,
                          'nombre': medico['nombre'],
                          'horas_atendidas': round(atendido / 60, 1),
                          'horas_disponibles': round(medico['minutos'] / 60, 1),
                          'porcentaje': round(porcentaje, 1)})
    resultado.sort(key=lambda fila: fila['porcentaje'], reverse=True)
    return resultado


def top_servicios(desde, hasta):
    """HU22 - Servicios más solicitados en el periodo (por cantidad)."""
    return consultar(SQL_TOP_SERVICIOS,
                     (desde.isoformat() if desde else '', desde or date.min,
                      hasta.isoformat() if hasta else '', hasta or date.max))


def tasa_cancelacion(desde, hasta):
    """HU22 - Tasa = canceladas / agendadas (los dos conteos en una consulta)."""
    fila = consultar(SQL_TASA,
                     (desde.isoformat() if desde else '', desde or date.min,
                      hasta.isoformat() if hasta else '', hasta or date.max))[0]
    total, canceladas = fila['total'], fila['canceladas']
    tasa = (canceladas * 100 / total) if total > 0 else 0
    return canceladas, total, round(tasa, 1)
