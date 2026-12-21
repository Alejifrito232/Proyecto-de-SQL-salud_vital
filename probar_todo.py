# Prueba de humo del proyecto Salud Vital.
# Llama cada función de app/consultas y muestra OK / FALLO por historia.
# Las operaciones que escriben usan datos de prueba propios (ids con "TEST")
# que se borran al final, para no alterar los datos de la demostración.
#
# Ejecutar desde la carpeta raíz del repositorio, con la base ya cargada:
#     py probar_todo.py
import os
import sys
from datetime import date, datetime, time, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

import psycopg2  # noqa: E402
import auth  # noqa: E402
import db  # noqa: E402
from consultas import (citas, catalogos, convenios, disponibilidad,  # noqa: E402
                       facturacion, medicos, pacientes, reportes)

RESULTADOS = []


def probar(nombre, accion):
    # Ejecuta la 'accion' (debe devolver True/False o lanzar) y guarda OK/FALLO.
    try:
        ok = accion()
        if ok is False:
            raise AssertionError('la función devolvió False')
        RESULTADOS.append((nombre, True, ''))
        print('OK    ', nombre)
    except Exception as error:  # noqa: BLE001
        RESULTADOS.append((nombre, False, str(error)))
        print('FALLO ', nombre, '->', error)


# ------------------------- utilidades de limpieza -------------------------

SQL_LIMPIEZA = [
    "DELETE FROM deuda WHERE numero_factura IN (SELECT f.numero FROM factura f JOIN consulta c ON c.codigo_consulta = f.codigo_consulta WHERE c.id_paciente = 'TESTPAC01')",
    "DELETE FROM factura WHERE codigo_consulta IN (SELECT codigo_consulta FROM consulta WHERE id_paciente = 'TESTPAC01')",
    "DELETE FROM cargo WHERE codigo_consulta IN (SELECT codigo_consulta FROM consulta WHERE id_paciente = 'TESTPAC01')",
    "DELETE FROM consulta WHERE id_paciente = 'TESTPAC01'",
    "DELETE FROM paciente_telefono WHERE id_paciente = 'TESTPAC01'",
    "DELETE FROM afiliado WHERE id_paciente IN ('TESTPAC01', 'TESTPAC02')",
    "DELETE FROM paciente_telefono WHERE id_paciente = 'TESTPAC02'",
    "DELETE FROM paciente WHERE identificacion = 'TESTPAC02'",
    "DELETE FROM paciente WHERE identificacion = 'TESTPAC01'",
    "DELETE FROM horario WHERE id_medico = 'TESTMED01'",
    "DELETE FROM medico_telefono WHERE id_medico = 'TESTMED01'",
    "DELETE FROM medico_especialidad WHERE id_medico = 'TESTMED01'",
    "DELETE FROM medico WHERE identificacion = 'TESTMED01'",
]


def limpiar():
    db.transaccion([(sql, ()) for sql in SQL_LIMPIEZA])


def preparar():
    # Deja un médico y un paciente de prueba, listos para los flujos.
    db.transaccion([
        (medicos.SQL_INSERTAR, ('TESTMED01', 'Prueba', 'Sistema', 'TM-TEST-01', None)),
        (medicos.SQL_INSERTAR_ESPECIALIDAD, ('TESTMED01', 'ESP01')),
        (medicos.SQL_INSERTAR_TELEFONO, ('TESTMED01', '300 000 0000')),
    ])
    # Franjas 00:00-23:59 para todos los días, así la prueba no depende de la hora.
    operaciones = []
    for dia in range(1, 8):
        operaciones.append((
        'INSERT INTO horario (id_medico, consecutivo, dia, hora_inicio, hora_fin) VALUES (%s, %s, %s, %s, %s)',
            ('TESTMED01', dia, dia, time(0, 0), time(23, 59)),
        ))
    db.transaccion(operaciones)
    pacientes.guardar(
        {'identificacion': 'TESTPAC01', 'nombres': 'Usuario', 'apellidos': 'De Prueba',
         'fecha_nacimiento': date(1990, 1, 1), 'calle': 'Calle Test', 'barrio': 'Barrio',
         'ciudad': 'Tuluá', 'categoria': 'PARTICULAR', 'id_codeudor': '',
         'codigo_aseguradora': '', 'numero_afiliacion': '', 'codigo_convenio': '',
         'codigo_carnet': ''}, [], True)


# ------------------------------- pruebas ----------------------------------

def main():
    limpiar()
    preparar()

    # HU01 - Autenticación
    probar('HU01 login correcto', lambda: auth.validar_login('recepcion', 'salud123'))
    probar('HU01 login inválido rechazado', lambda: auth.validar_login('recepcion', 'malo') is False)

    # HU02 - Pacientes
    probar('HU02 listar pacientes', lambda: len(pacientes.listar_pacientes()) >= 15)
    probar('HU02 buscar por id', lambda: pacientes.listar_pacientes('1012345678'))
    probar('HU02 detalle + edad calculada', lambda: pacientes.detalle('1034567890')['edad'] > 0)

    def hu02_eliminar():
        pacientes.guardar(
            {'identificacion': 'TESTPAC02', 'nombres': 'Borrar', 'apellidos': 'Prueba',
             'fecha_nacimiento': date(1995, 5, 5), 'calle': 'Calle', 'barrio': 'Barrio',
             'ciudad': 'Tuluá', 'categoria': 'AFILIADO', 'id_codeudor': '',
             'codigo_aseguradora': 'ASEG01', 'numero_afiliacion': 'TEST-0002',
             'codigo_convenio': '', 'codigo_carnet': ''}, ['300 000 0002'], True)
        ok, _msg = pacientes.eliminar('TESTPAC02')
        return ok and pacientes.obtener('TESTPAC02') is None
    probar('HU02 eliminar paciente', hu02_eliminar)

    def hu02_eliminar_en_uso():
        # 1012345678 tiene citas: la llave foránea debe impedir el borrado.
        try:
            pacientes.eliminar('1012345678')
        except psycopg2.errors.ForeignKeyViolation:
            return pacientes.obtener('1012345678') is not None
        return False
    probar('HU02 no elimina paciente con citas', hu02_eliminar_en_uso)

    # HU04 - Costos por tipo
    probar('HU04 costos vigentes', lambda: len(catalogos.costos_tipos()) >= 4)

    # HU05 - Descuentos de convenios
    probar('HU05 buscar convenio', lambda: len(convenios.buscar('Textiles')) >= 1)
    probar('HU05 detalle con descuentos', lambda: len(convenios.detalle('CNV01')['descuentos']) >= 1)

    # HU06 - Costo total con descuento (CNV01, TC01 = 15 %)
    def hu06():
        res, err = convenios.calcular_costo_total('1034567890', 'TC01', date.today())
        return err == '' and res['descuento'] == Decimal('15')
    probar('HU06 costo total con descuento', hu06)

    # HU03 - Disponibilidad
    probar('HU03 disponibilidad (futuro, sin cruces)',
           lambda: len(disponibilidad.medicos_disponibles('ESP01', date.today() + timedelta(days=1),
                                                          time(9, 0), 60)) >= 1)

    # HU07 - Agendar y rechazar cruce
    futuro = date.today() + timedelta(days=15)
    estado = {}

    def hu07_agendar():
        ok, msg = citas.agendar(futuro, time(10, 0), 'TESTPAC01', 'TESTMED01', 'TC01')
        estado['cita_agendada'] = ok
        return ok

    def hu07_cruce_rechazado():
        ok, _msg = citas.agendar(futuro, time(10, 0), 'TESTPAC01', 'TESTMED01', 'TC01')
        return ok is False  # debe negarse por cruce

    probar('HU07 agendar cita', hu07_agendar)
    probar('HU07 cruce rechazado', hu07_cruce_rechazado)

    # HU08 - Cancelar
    def hu08():
        pendientes = [c for c in citas.citas_programadas()
                      if c['id_medico'] == 'TESTMED01' and c['fecha'] == futuro]
        if not pendientes:
            return False
        ok, _msg = citas.cancelar(pendientes[0]['codigo_consulta'])
        return ok
    probar('HU08 cancelar cita', hu08)

    # HU09 - Llegada (sobre una cita PROGRAMADA de hoy)
    def hu09():
        ok, _msg = citas.agendar(date.today(), time(7, 0), 'TESTPAC01', 'TESTMED01', 'TC01')
        hoy = citas.citas_pendientes_de_hoy('TESTPAC01')
        ok2, _msg2 = citas.registrar_llegada(hoy[0]['codigo_consulta'])
        estado['cita_en_curso'] = hoy[0]['codigo_consulta']
        return ok and ok2
    probar('HU09 registrar llegada', hu09)

    # HU10 - Turno sin cita (médico disponible ahora)
    def hu10():
        ok, _msg = citas.asignar_turno('TESTPAC01', 'TESTMED01', 'TC01')
        return ok
    probar('HU10 asignar turno sin cita', hu10)

    # HU11 - Cargar cargo (sobre la cita EN_CURSO de HU09)
    def hu11():
        ok, _msg = facturacion.agregar_cargo(estado['cita_en_curso'], 'SV01', 2)
        return ok
    probar('HU11 cargar servicio', hu11)

    # HU12 - Generar factura (total = consulta + cargos, pagado 0 -> deuda)
    def hu12():
        ok, _msg = facturacion.facturar(estado['cita_en_curso'], Decimal('0'))
        detalle = facturacion.detalle(estado['cita_en_curso'])
        return ok and detalle['total'] > 0
    probar('HU12 generar factura', hu12)

    # HU13 - Deuda generada + marcar pagada
    def hu13():
        pendientes = facturacion.deudas_pendientes('TESTPAC01')
        if not pendientes:
            return False
        ok, _msg = facturacion.marcar_pagada(pendientes[0]['numero_factura'])
        return ok
    probar('HU13 registrar y pagar deuda', hu13)

    # HU14 - Modificar tarifa (se cambia y se restaura)
    def hu14():
        original = catalogos.obtener_tipo('TC01')
        catalogos.actualizar('tipo_consulta', 'TC01',
                             [original['nombre'], original['costo'] + 1000, original['duracion_minutos']])
        nuevo = catalogos.obtener_tipo('TC01')
        catalogos.actualizar('tipo_consulta', 'TC01',
                             [original['nombre'], original['costo'], original['duracion_minutos']])
        return nuevo['costo'] == original['costo'] + 1000
    probar('HU14 modificar tarifa', hu14)

    # HU15 - Descuentos y beneficios de convenio (agregar y quitar)
    def hu15():
        ok1, _m = convenios.agregar_beneficio('CNV01', 'Beneficio de prueba smoke')
        ok2, _m2 = convenios.quitar_beneficio('CNV01', 'Beneficio de prueba smoke')
        return ok1 and ok2
    probar('HU15 beneficio convenio', hu15)

    # HU16 - Alta de médico + franja (revisamos en detalle)
    def hu16():
        ficha = medicos.detalle('TESTMED01')
        return ficha['especialidades'] and ficha['franjas']
    probar('HU16 médico con horarios', hu16)

    # HU17 - Catálogos (crear y eliminar una especialidad de prueba)
    def hu17():
        catalogos.crear('especialidad', ['ESPTEST', 'Especialidad de Prueba'])
        catalogos.eliminar('especialidad', 'ESPTEST')
        return True
    probar('HU17 catálogo alta/baja', hu17)

    # HU18 - Servicios y especialidades
    def hu18():
        servicios, agrupadas = reportes.servicios_y_especialidades()
        return len(servicios) >= 8 and len(agrupadas) >= 6
    probar('HU18 servicios y especialidades', hu18)

    # HU19 - Citas de un paciente
    def hu19():
        lista = citas.citas_de_paciente('1012345678', None, None, '')
        return len(lista) >= 1
    probar('HU19 citas de un paciente', hu19)

    # HU20 - Ingresos del mes actual
    def hu20():
        hoy = date.today()
        filas, total = reportes.ingresos_del_mes(hoy.month, hoy.year)
        return isinstance(total, Decimal)
    probar('HU20 ingresos del mes', hu20)

    # HU21 - Ocupación
    def hu21():
        filas = reportes.ocupacion(date.today() - timedelta(days=90), date.today(), '')
        return len(filas) >= 1
    probar('HU21 ocupación de médicos', hu21)

    def hu21_todas_las_franjas():
        # M001 trabaja 8 h de lunes a viernes y 4 h el sábado (más el domingo):
        # en 7 días seguidos debe sumar más de 40 h disponibles, no solo una franja.
        hoy = date.today()
        filas = reportes.ocupacion(hoy, hoy + timedelta(days=6), 'ESP01')
        m001 = [f for f in filas if f['identificacion'] == 'M001']
        return m001 and m001[0]['horas_disponibles'] >= 40
    probar('HU21 suma todas las franjas del médico', hu21_todas_las_franjas)

    # HU22 - Top servicios + tasa de cancelación
    def hu22():
        top = reportes.top_servicios(date.today() - timedelta(days=90), date.today())
        canceladas, total, tasa = reportes.tasa_cancelacion(date.today() - timedelta(days=90), date.today())
        return len(top) >= 1 and total >= 1
    probar('HU22 top servicios y cancelación', hu22)

    # ------------------------------ limpieza ------------------------------
    try:
        limpiar()
    except psycopg2.Error as error:  # noqa: PERF203
        print('Aviso: limpieza falló ->', error)

    # ------------------------------ reporte -------------------------------
    print('\n================= RESUMEN =================')
    fallos = [r for r in RESULTADOS if not r[1]]
    for nombre, ok, _ in RESULTADOS:
        print(('OK   ' if ok else 'FALLO'), nombre)
    print('\nTotal pruebas:', len(RESULTADOS), '| FALLOS:', len(fallos))
    sys.exit(1 if fallos else 0)


if __name__ == '__main__':
    main()
