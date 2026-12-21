-- =====================================================================
-- 03_consultas_referencia.sql
-- Copia comentada de TODAS las consultas SQL de la aplicación.
-- Las consultas las escribió el equipo a mano en app/consultas/*.py;
-- "py sql/generar_referencia.py" solo las copia aquí, sin cambiarlas,
-- para revisarlas juntas. Los %s son los parámetros que psycopg2
-- envía por separado (consultas parametrizadas).
-- Cada bloque indica la HU y la función de Python donde se usa.
-- =====================================================================

-- ---------------------------------------------------------------
-- Módulo: consultas/pacientes.py
-- ---------------------------------------------------------------
-- HU02 (listar_pacientes) - Lista pacientes; si hay texto, filtra por id o nombre.
-- const: SQL_LISTAR
SELECT identificacion, nombres, apellidos, fecha_nacimiento, ciudad, categoria
FROM paciente
WHERE (%s = '' OR identificacion ILIKE %s OR nombres ILIKE %s OR apellidos ILIKE %s)
ORDER BY apellidos, nombres;

-- HU02 (obtener) - Trae un paciente por su identificación.
-- const: SQL_OBTENER
SELECT identificacion, nombres, apellidos, fecha_nacimiento, calle, barrio,
       ciudad, categoria, id_codeudor
FROM paciente
WHERE identificacion = %s;

-- HU02 (detalle) - Teléfonos de un paciente.
-- const: SQL_TELEFONOS
SELECT telefono
FROM paciente_telefono
WHERE id_paciente = %s
ORDER BY telefono;

-- HU02 (detalle) - Datos de afiliado con el nombre de la aseguradora.
-- const: SQL_AFILIADO
SELECT a.numero_afiliacion, s.codigo, s.nombre AS aseguradora
FROM afiliado a
JOIN aseguradora s ON s.codigo = a.codigo_aseguradora
WHERE a.id_paciente = %s;

-- HU02 (detalle) - Convenio del paciente con fechas de vigencia.
-- const: SQL_CONVENIO
SELECT pc.codigo_convenio, pc.codigo_carnet, cv.fecha_inicio, cv.fecha_fin
FROM paciente_convenio pc
JOIN convenio cv ON cv.codigo = pc.codigo_convenio
WHERE pc.id_paciente = %s;

-- HU02 (guardar, paciente nuevo) - Inserta la fila principal del paciente.
-- const: SQL_INSERTAR
INSERT INTO paciente (identificacion, nombres, apellidos, fecha_nacimiento,
                      calle, barrio, ciudad, categoria, id_codeudor)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);

-- HU02 (guardar, paciente existente) - Actualiza los datos del paciente.
-- const: SQL_ACTUALIZAR
UPDATE paciente
SET nombres = %s, apellidos = %s, fecha_nacimiento = %s, calle = %s,
    barrio = %s, ciudad = %s, categoria = %s, id_codeudor = %s
WHERE identificacion = %s;

-- HU02 (guardar) - Limpia el subtipo anterior antes de insertar el nuevo.
-- const: SQL_BORRAR_AFILIADO
DELETE FROM afiliado
WHERE id_paciente = %s;

-- HU02 (guardar) - Limpia el convenio anterior si el paciente cambia de categoría.
-- const: SQL_BORRAR_CONVENIO
DELETE FROM paciente_convenio
WHERE id_paciente = %s;

-- HU02 (guardar) - Inserta el teléfono en la tabla de varios valores.
-- const: SQL_INSERTAR_TELEFONO
INSERT INTO paciente_telefono (id_paciente, telefono)
VALUES (%s, %s);

-- HU02 (guardar) - Limpia los teléfonos anteriores para volver a guardarlos.
-- const: SQL_BORRAR_TELEFONOS
DELETE FROM paciente_telefono
WHERE id_paciente = %s;

-- HU02 (guardar) - Subtipo AFILIADO: seguro y número de afiliación.
-- const: SQL_INSERTAR_AFILIADO
INSERT INTO afiliado (id_paciente, codigo_aseguradora, numero_afiliacion)
VALUES (%s, %s, %s);

-- HU02 (guardar) - Subtipo CONVENIO: convenio y número de carnet.
-- const: SQL_INSERTAR_CONVENIO
INSERT INTO paciente_convenio (id_paciente, codigo_convenio, codigo_carnet)
VALUES (%s, %s, %s);

-- HU02 (eliminar) - Borra la fila principal del paciente. Antes se borran sus
-- teléfonos y su subtipo; si tiene consultas o es codeudor de otro paciente,
-- la llave foránea lo impide (ForeignKeyViolation) y no se borra nada.
-- const: SQL_ELIMINAR
DELETE FROM paciente
WHERE identificacion = %s;

-- HU02 (formulario) - Catálogo de aseguradoras para el combo.
-- const: SQL_LISTA_ASEGURADORAS
SELECT codigo, nombre
FROM aseguradora
ORDER BY nombre;

-- HU02 (formulario) - Convenios disponibles para el combo, con su empresa.
-- const: SQL_LISTA_CONVENIOS
SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nombre AS empresa
FROM convenio cv
JOIN empresa e ON e.nit = cv.nit_empresa
ORDER BY cv.codigo;


-- ---------------------------------------------------------------
-- Módulo: consultas/disponibilidad.py
-- ---------------------------------------------------------------
-- HU03 (medicos_disponibles) - Médicos con la especialidad pedida
-- (texto vacío = todas las especialidades).
-- const: SQL_MEDICOS
SELECT m.identificacion, m.nombres, m.apellidos, me.codigo_especialidad
FROM medico m
JOIN medico_especialidad me ON me.id_medico = m.identificacion
WHERE (%s = '' OR me.codigo_especialidad = %s)
ORDER BY m.apellidos, m.nombres;

-- HU03 (medicos_disponibles) - Franjas de trabajo del día de la semana pedido
-- (1 = lunes ... 7 = domingo).
-- const: SQL_FRANJAS_DIA
SELECT id_medico, hora_inicio, hora_fin
FROM horario
WHERE dia = %s
ORDER BY id_medico, hora_inicio;

-- HU03 (medicos_disponibles) - Citas que bloquean al médico en una fecha
-- (canceladas y finalizadas no bloquean, tal como define el informe).
-- const: SQL_CITAS_DIA
SELECT c.id_medico, c.hora, t.duracion_minutos
FROM consulta c
JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
WHERE c.fecha = %s AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO');


-- ---------------------------------------------------------------
-- Módulo: consultas/catalogos.py
-- ---------------------------------------------------------------
-- --- Tipos de consulta ---
-- HU04 (costos_tipos) - Muestra el costo vigente de cada tipo de consulta.
-- const: SQL_COSTOS
SELECT codigo, nombre, costo, duracion_minutos
FROM tipo_consulta
ORDER BY nombre;

-- HU04/HU07 (obtener_tipo) - Datos de un tipo de consulta por su código.
-- const: SQL_TIPO_POR_CODIGO
SELECT codigo, nombre, costo, duracion_minutos
FROM tipo_consulta
WHERE codigo = %s;

-- HU14/HU17 (actualizar_tipo / crear_tipo) - El administrador cambia la tarifa.
-- const: SQL_ACTUALIZAR_TIPO
UPDATE tipo_consulta
SET nombre = %s, costo = %s, duracion_minutos = %s
WHERE codigo = %s;

-- HU17 (crear_tipo) - Registra un tipo de consulta nuevo.
-- const: SQL_INSERTAR_TIPO
INSERT INTO tipo_consulta (codigo, nombre, costo, duracion_minutos)
VALUES (%s, %s, %s, %s);

-- HU17 (eliminar_tipo) - Borra un tipo de consulta (falla si está en uso).
-- const: SQL_ELIMINAR_TIPO
DELETE FROM tipo_consulta
WHERE codigo = %s;

-- --- Aseguradoras ---
-- HU02/HU17 (listar_aseguradoras) - Listado simple del catálogo.
-- const: SQL_LISTAR_ASEGURADORAS
SELECT codigo, nombre
FROM aseguradora
ORDER BY nombre;

-- HU17 (crear_aseguradora) - Nueva aseguradora.
-- const: SQL_INSERTAR_ASEGURADORA
INSERT INTO aseguradora (codigo, nombre)
VALUES (%s, %s);

-- HU17 (actualizar_aseguradora) - Cambia el nombre de la aseguradora.
-- const: SQL_ACTUALIZAR_ASEGURADORA
UPDATE aseguradora
SET nombre = %s
WHERE codigo = %s;

-- HU17 (eliminar_aseguradora) - Borra una aseguradora (falla si está en uso).
-- const: SQL_ELIMINAR_ASEGURADORA
DELETE FROM aseguradora
WHERE codigo = %s;

-- --- Especialidades ---
-- HU16/HU17 (listar_especialidades) - Listado simple del catálogo.
-- const: SQL_LISTAR_ESPECIALIDADES
SELECT codigo, nombre
FROM especialidad
ORDER BY nombre;

-- HU17 (crear_especialidad) - Nueva especialidad.
-- const: SQL_INSERTAR_ESPECIALIDAD
INSERT INTO especialidad (codigo, nombre)
VALUES (%s, %s);

-- HU17 (actualizar_especialidad) - Cambia el nombre de la especialidad.
-- const: SQL_ACTUALIZAR_ESPECIALIDAD
UPDATE especialidad
SET nombre = %s
WHERE codigo = %s;

-- HU17 (eliminar_especialidad) - Borra una especialidad (falla si está en uso).
-- const: SQL_ELIMINAR_ESPECIALIDAD
DELETE FROM especialidad
WHERE codigo = %s;

-- --- Servicios ---
-- HU11/HU17 (listar_servicios) - Listado simple del catálogo.
-- const: SQL_LISTAR_SERVICIOS
SELECT codigo, nombre, costo
FROM servicio
ORDER BY nombre;

-- HU11 (obtener_servicio) - Costo actual de un servicio (se guarda histórico en el cargo).
-- const: SQL_SERVICIO_POR_CODIGO
SELECT codigo, nombre, costo
FROM servicio
WHERE codigo = %s;

-- HU17 (crear_servicio) - Nuevo servicio con su costo.
-- const: SQL_INSERTAR_SERVICIO
INSERT INTO servicio (codigo, nombre, costo)
VALUES (%s, %s, %s);

-- HU17 (actualizar_servicio) - Cambia nombre o costo del servicio.
-- const: SQL_ACTUALIZAR_SERVICIO
UPDATE servicio
SET nombre = %s, costo = %s
WHERE codigo = %s;

-- HU17 (eliminar_servicio) - Borra un servicio (falla si está en uso).
-- const: SQL_ELIMINAR_SERVICIO
DELETE FROM servicio
WHERE codigo = %s;

-- --- Empresas (clientes de convenios) ---
-- HU17 (listar_empresas) - Listado simple del catálogo.
-- const: SQL_LISTAR_EMPRESAS
SELECT nit, nombre
FROM empresa
ORDER BY nombre;

-- HU17 (detallar_empresa) - Teléfonos registrados de una empresa.
-- const: SQL_TELEFONOS_EMPRESA
SELECT telefono
FROM empresa_telefono
WHERE nit = %s
ORDER BY telefono;

-- HU17 (crear_empresa) - Nueva empresa.
-- const: SQL_INSERTAR_EMPRESA
INSERT INTO empresa (nit, nombre)
VALUES (%s, %s);

-- HU17 (actualizar_empresa) - Cambia el nombre de la empresa.
-- const: SQL_ACTUALIZAR_EMPRESA
UPDATE empresa
SET nombre = %s
WHERE nit = %s;

-- HU17 (crear_empresa) - Teléfono adicional de la empresa (mismo transaction).
-- const: SQL_INSERTAR_TELEFONO_EMPRESA
INSERT INTO empresa_telefono (nit, telefono)
VALUES (%s, %s);

-- HU17 (eliminar_empresa) - Primero los teléfonos y luego la empresa.
-- const: SQL_ELIMINAR_TELEFONOS_EMPRESA
DELETE FROM empresa_telefono
WHERE nit = %s;

-- HU17 (eliminar_empresa) - Falla si la empresa tiene convenios (llave foránea).
-- const: SQL_ELIMINAR_EMPRESA
DELETE FROM empresa
WHERE nit = %s;


-- ---------------------------------------------------------------
-- Módulo: consultas/convenios.py
-- ---------------------------------------------------------------
-- HU05 (buscar) - Convenios con su empresa; filtro opcional por código o nombre.
-- const: SQL_BUSCAR
SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nit, e.nombre AS empresa
FROM convenio cv
         JOIN empresa e ON e.nit = cv.nit_empresa
WHERE (%s = '' OR cv.codigo ILIKE %s OR e.nombre ILIKE %s)
ORDER BY cv.codigo;

-- HU05 (detalle) - Un convenio con el nombre de su empresa.
-- const: SQL_DETALLE
SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nit, e.nombre AS empresa
FROM convenio cv
         JOIN empresa e ON e.nit = cv.nit_empresa
WHERE cv.codigo = %s;

-- HU05 (detalle) - Descuentos del convenio con el nombre del tipo de consulta.
-- const: SQL_DESCUENTOS
SELECT dc.codigo_tipo, t.nombre AS tipo, dc.porcentaje
FROM descuento_convenio dc
         JOIN tipo_consulta t ON t.codigo = dc.codigo_tipo
WHERE dc.codigo_convenio = %s
ORDER BY t.nombre;

-- HU05 (detalle) - Beneficios pactados del convenio.
-- const: SQL_BENEFICIOS
SELECT beneficio
FROM convenio_beneficio
WHERE codigo_convenio = %s
ORDER BY beneficio;

-- HU06/HU07/HU10 (descuento_vigente) - Porcentaje aplicable al paciente por el
-- tipo pedido, solo si tiene convenio y este está vigente en esa fecha.
-- const: SQL_DESCUENTO_VIGENTE
SELECT dc.porcentaje
FROM paciente_convenio pc
         JOIN convenio cv ON cv.codigo = pc.codigo_convenio
         JOIN descuento_convenio dc ON dc.codigo_convenio = pc.codigo_convenio
WHERE pc.id_paciente = %s
  AND dc.codigo_tipo = %s
  AND cv.fecha_inicio <= %s
  AND cv.fecha_fin >= %s;

-- HU15 (crear_convenio) - Nuevo convenio de una empresa con sus fechas.
-- const: SQL_INSERTAR
INSERT INTO convenio (codigo, nit_empresa, fecha_inicio, fecha_fin)
VALUES (%s, %s, %s, %s);

-- HU15 (actualizar_fechas) - Renueva o corrige la vigencia del convenio.
-- const: SQL_ACTUALIZAR
UPDATE convenio
SET fecha_inicio = %s, fecha_fin = %s
WHERE codigo = %s;

-- HU15 (eliminar_convenio) - Falla si hay pacientes afiliados al convenio.
-- const: SQL_ELIMINAR
DELETE FROM convenio
WHERE codigo = %s;

-- HU15 (agregar_descuento) - Descuento del convenio para un tipo de consulta.
-- const: SQL_INSERTAR_DESCUENTO
INSERT INTO descuento_convenio (codigo_convenio, codigo_tipo, porcentaje)
VALUES (%s, %s, %s);

-- HU15 (quitar_descuento) - Quita el descuento pactado.
-- const: SQL_ELIMINAR_DESCUENTO
DELETE FROM descuento_convenio
WHERE codigo_convenio = %s AND codigo_tipo = %s;

-- HU15 (agregar_beneficio) - Beneficio nuevo del convenio.
-- const: SQL_INSERTAR_BENEFICIO
INSERT INTO convenio_beneficio (codigo_convenio, beneficio)
VALUES (%s, %s);

-- HU15 (quitar_beneficio) - Quita un beneficio.
-- const: SQL_ELIMINAR_BENEFICIO
DELETE FROM convenio_beneficio
WHERE codigo_convenio = %s AND beneficio = %s;

-- HU15 (buscar_empresas) - Empresas para el combo de convenio nuevo.
-- const: SQL_EMPRESAS
SELECT nit, nombre
FROM empresa
ORDER BY nombre;


-- ---------------------------------------------------------------
-- Módulo: consultas/citas.py
-- ---------------------------------------------------------------
-- HU07/HU10 (agendar / asignar_turno) - Inserta la cita nueva y devuelve su código.
-- numero_turno y hora_llegada entran NULL cuando la cita es agendada normal.
-- const: SQL_INSERCION
INSERT INTO consulta (fecha, hora, estado, numero_turno, hora_llegada,
                      descuento_aplicado, costo_aplicado,
                      id_paciente, id_medico, codigo_tipo)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    RETURNING codigo_consulta;

-- HU08/HU11/HU12 (obtener / validaciones) - Todas las columnas de una cita.
-- const: SQL_OBTENER
SELECT codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada,
       descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo
FROM consulta
WHERE codigo_consulta = %s;

-- HU08 (citas_programadas) - Citas pendientes desde hoy, con nombre del tipo.
-- const: SQL_PROGRAMADAS
SELECT codigo_consulta, fecha, hora, id_paciente, id_medico,
       codigo_tipo, estado
FROM consulta
WHERE estado = 'PROGRAMADA' AND fecha >= %s
ORDER BY fecha, hora;

-- HU11/HU12 (citas_en_curso) - Citas en curso del día para facturar o cobrar.
-- const: SQL_EN_CURSO
SELECT codigo_consulta, fecha, hora, id_paciente, id_medico,
       codigo_tipo, numero_turno
FROM consulta
WHERE estado = 'EN_CURSO'
ORDER BY codigo_consulta DESC;

-- HU08 (cancelar) - Cambia el estado; nunca se borra la fila (regla del informe).
-- const: SQL_CANCELAR
UPDATE consulta
SET estado = 'CANCELADA'
WHERE codigo_consulta = %s;

-- HU09 (registrar_llegada) - Llega el paciente: guarda la hora y pasa a EN_CURSO.
-- const: SQL_LLEGADA
UPDATE consulta
SET estado = 'EN_CURSO', hora_llegada = %s
WHERE codigo_consulta = %s;

-- HU09 (registrar_llegada) - Citas programadas de un paciente para hoy.
-- const: SQL_CITAS_PACIENTE_HOY
SELECT c.codigo_consulta, c.fecha, c.hora, c.id_medico, t.nombre AS tipo
FROM consulta c
         JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
WHERE c.id_paciente = %s AND c.fecha = %s AND c.estado = 'PROGRAMADA'
ORDER BY c.hora;

-- HU10 (asignar_turno) - Último turno asignado en una fecha (para +1).
-- const: SQL_MAX_TURNO
SELECT COALESCE(MAX(numero_turno), 0) AS ultimo
FROM consulta
WHERE fecha = %s;

-- HU07/HU10 (validaciones) - Franjas del médico en el día de la semana pedido.
-- const: SQL_FRANJAS_MEDICO
SELECT hora_inicio, hora_fin
FROM horario
WHERE id_medico = %s AND dia = %s
ORDER BY hora_inicio;

-- HU07/HU10 (validaciones) - Horas ocupadas del médico en la fecha dada.
-- const: SQL_CITAS_MEDICO_DIA
SELECT c.hora, t.duracion_minutos
FROM consulta c
         JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
WHERE c.fecha = %s AND c.id_medico = %s
  AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO');

-- HU16 (formulario de citas) - Combo de médicos.
-- const: SQL_LISTA_MEDICOS
SELECT identificacion, nombres, apellidos
FROM medico
ORDER BY apellidos, nombres;

-- HU19 (citas_de_paciente) - Historial de citas con filtros opcionales de
-- fecha y estado (patrón fijo "%s = '' OR ...", sin SQL dinámico).
-- const: SQL_CITAS_DE_PACIENTE
SELECT c.codigo_consulta, c.fecha, c.hora, c.estado, c.numero_turno,
       c.id_medico, t.nombre AS tipo
FROM consulta c
         JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
         JOIN medico m ON m.identificacion = c.id_medico
WHERE c.id_paciente = %s
  AND (%s = '' OR c.fecha >= %s)
  AND (%s = '' OR c.fecha <= %s)
  AND (%s = '' OR c.estado = %s)
ORDER BY c.fecha DESC, c.hora DESC;

-- Apoyo de pantallas (HU08/HU09/HU12...) - Nombre de todos los pacientes.
-- const: SQL_MAPA_PACIENTES
SELECT identificacion, nombres, apellidos
FROM paciente;

-- Apoyo de pantallas - Nombre de todos los médicos.
-- const: SQL_MAPA_MEDICOS
SELECT identificacion, nombres, apellidos
FROM medico;


-- ---------------------------------------------------------------
-- Módulo: consultas/medicos.py
-- ---------------------------------------------------------------
-- HU16 (listar) - Listado de médicos con su supervisor.
-- const: SQL_LISTAR
SELECT identificacion, nombres, apellidos, registro_medico, id_supervisor
FROM medico
ORDER BY apellidos, nombres;

-- HU16 (obtener) - Un médico por identificación.
-- const: SQL_OBTENER
SELECT identificacion, nombres, apellidos, registro_medico, id_supervisor
FROM medico
WHERE identificacion = %s;

-- HU16 (detalle) - Especialidades asignadas al médico.
-- const: SQL_ESPECIALIDADES_DE
SELECT me.codigo_especialidad, e.nombre
FROM medico_especialidad me
         JOIN especialidad e ON e.codigo = me.codigo_especialidad
WHERE me.id_medico = %s
ORDER BY e.nombre;

-- HU16 (detalle) - Teléfonos del médico.
-- const: SQL_TELEFONOS_DE
SELECT telefono
FROM medico_telefono
WHERE id_medico = %s
ORDER BY telefono;

-- HU16 (detalle) - Franjas de horario del médico.
-- const: SQL_FRANJAS_DE
SELECT consecutivo, dia, hora_inicio, hora_fin
FROM horario
WHERE id_medico = %s
ORDER BY dia, hora_inicio;

-- HU16 (guardar) - Alta del médico.
-- const: SQL_INSERTAR
INSERT INTO medico (identificacion, nombres, apellidos, registro_medico, id_supervisor)
VALUES (%s, %s, %s, %s, %s);

-- HU16 (guardar) - Cambio de datos del médico.
-- const: SQL_ACTUALIZAR
UPDATE medico
SET nombres = %s, apellidos = %s, registro_medico = %s, id_supervisor = %s
WHERE identificacion = %s;

-- HU16 (guardar) - Reemplazo de especialidades y teléfonos: borrar, volver a insertar.
-- const: SQL_BORRAR_ESPECIALIDADES
DELETE FROM medico_especialidad
WHERE id_medico = %s;

-- HU16 (guardar) - Teléfono del médico.
-- const: SQL_INSERTAR_TELEFONO
INSERT INTO medico_telefono (id_medico, telefono)
VALUES (%s, %s);

-- HU16 (guardar) - Borrar teléfonos anteriores del médico.
-- const: SQL_BORRAR_TELEFONOS
DELETE FROM medico_telefono
WHERE id_medico = %s;

-- HU16 (guardar) - Una especialidad asignada.
-- const: SQL_INSERTAR_ESPECIALIDAD
INSERT INTO medico_especialidad (id_medico, codigo_especialidad)
VALUES (%s, %s);

-- HU16 (eliminar) - Se borran primero los "hijos" (horario, teléfonos, especialidades).
-- const: SQL_BORRAR_ESPECIALIDADES_POR_ID
DELETE FROM medico_especialidad
WHERE id_medico = %s;

-- HU16 (eliminar) - Borrar las franjas del médico.
-- const: SQL_BORRAR_HORARIOS
DELETE FROM horario
WHERE id_medico = %s;

-- HU16 (eliminar) - Falla si el médico tiene consultas (llave foránea).
-- const: SQL_ELIMINAR
DELETE FROM medico
WHERE identificacion = %s;

-- HU16 (agregar_franja) - Último consecutivo de horario de ese médico.
-- const: SQL_MAX_CONSECUTIVO
SELECT COALESCE(MAX(consecutivo), 0) AS ultimo
FROM horario
WHERE id_medico = %s;

-- HU16 (agregar_franja) - Inserta la franja nueva.
-- const: SQL_INSERTAR_FRANJA
INSERT INTO horario (id_medico, consecutivo, dia, hora_inicio, hora_fin)
VALUES (%s, %s, %s, %s, %s);

-- HU16 (eliminar_franja) - Quita una franja concreta.
-- const: SQL_ELIMINAR_FRANJA
DELETE FROM horario
WHERE id_medico = %s AND consecutivo = %s;


-- ---------------------------------------------------------------
-- Módulo: consultas/facturacion.py
-- ---------------------------------------------------------------
-- HU11 (agregar_cargo) - Máximo consecutivo de cargos de la consulta (+1).
-- const: SQL_MAX_CONSECUTIVO
SELECT COALESCE(MAX(consecutivo), 0) AS ultimo
FROM cargo
WHERE codigo_consulta = %s;

-- HU11 (agregar_cargo) - Inserta el cargo con precio histórico del servicio.
-- const: SQL_INSERTAR_CARGO
INSERT INTO cargo (codigo_consulta, consecutivo, codigo_servicio,
                   fecha_hora, cantidad, precio_unitario)
VALUES (%s, %s, %s, %s, %s, %s);

-- HU11/HU12 (detalle_cargos) - Cargos de la consulta con nombre del servicio.
-- const: SQL_CARGOS
SELECT ca.consecutivo, s.nombre AS servicio, ca.cantidad, ca.precio_unitario
FROM cargo ca
         JOIN servicio s ON s.codigo = ca.codigo_servicio
WHERE ca.codigo_consulta = %s
ORDER BY ca.consecutivo;

-- HU11/HU12 (validaciones) - Consulta si ya tiene factura (no admite más cargos).
-- const: SQL_TIENE_FACTURA
SELECT numero
FROM factura
WHERE codigo_consulta = %s;

-- HU12 (facturar) - Crea la factura de hoy; RETURNING entrega el número.
-- const: SQL_INSERTAR_FACTURA
INSERT INTO factura (codigo_consulta, fecha)
VALUES (%s, %s)
    RETURNING numero;

-- HU12 (facturar) - La consulta atendida queda FINALIZADA.
-- const: SQL_FINALIZAR
UPDATE consulta
SET estado = 'FINALIZADA'
WHERE codigo_consulta = %s;

-- HU13 (facturar) - Si pagó de menos, nace la deuda PENDIENTE por la diferencia.
-- INSERT ... SELECT copia el número de la factura recién creada en la transacción.
-- El último parámetro repetido actúa de condición: si valor es 0 no se inserta.
-- const: SQL_INSERTAR_DEUDA
INSERT INTO deuda (numero_factura, fecha_registro, valor, estado)
SELECT f.numero, %s, %s, 'PENDIENTE'
FROM factura f
WHERE f.codigo_consulta = %s AND %s > 0;

-- HU13 (deudas_pendientes) - Deudas con el paciente asociado (factura -> cita).
-- const: SQL_DEUDAS_PENDIENTES
SELECT d.numero_factura, d.fecha_registro, d.valor, f.fecha AS fecha_factura,
       c.id_paciente
FROM deuda d
         JOIN factura f ON f.numero = d.numero_factura
         JOIN consulta c ON c.codigo_consulta = f.codigo_consulta
WHERE d.estado = 'PENDIENTE' AND (%s = '' OR c.id_paciente LIKE %s)
ORDER BY d.fecha_registro;

-- HU13 (deudas_de_paciente) - Todas las deudas de un paciente (con su estado).
-- const: SQL_DEUDAS_PACIENTE
SELECT d.numero_factura, d.fecha_registro, d.valor, d.estado
FROM deuda d
         JOIN factura f ON f.numero = d.numero_factura
         JOIN consulta c ON c.codigo_consulta = f.codigo_consulta
WHERE c.id_paciente = %s
ORDER BY d.fecha_registro;

-- HU13 (marcar_pagada) - La deuda pasa a PAGADA.
-- const: SQL_MARCAR_PAGADA
UPDATE deuda
SET estado = 'PAGADA'
WHERE numero_factura = %s AND estado = 'PENDIENTE';


-- ---------------------------------------------------------------
-- Módulo: consultas/reportes.py
-- ---------------------------------------------------------------
-- HU18 (servicios_y_especialidades) - Catálogo de servicios con su costo.
-- const: SQL_SERVICIOS
SELECT codigo, nombre, costo
FROM servicio
ORDER BY nombre;

-- HU18 (servicios_y_especialidades) - Especialidades con sus médicos.
-- const: SQL_ESPECIALIDADES_MEDICOS
SELECT e.codigo, e.nombre AS especialidad,
       m.identificacion, m.nombres, m.apellidos
FROM especialidad e
         JOIN medico_especialidad me ON me.codigo_especialidad = e.codigo
         JOIN medico m ON m.identificacion = me.id_medico
ORDER BY e.nombre, m.apellidos;

-- HU20 (ingresos_del_mes) - Subtotal por servicio adicional, solo de
-- consultas facturadas en el mes y año pedidos.
-- const: SQL_INGRESOS_MES
SELECT s.codigo, s.nombre,
       SUM(ca.cantidad) AS unidades,
       SUM(ca.cantidad * ca.precio_unitario) AS subtotal
FROM cargo ca
         JOIN factura f ON f.codigo_consulta = ca.codigo_consulta
         JOIN servicio s ON s.codigo = ca.codigo_servicio
WHERE EXTRACT(MONTH FROM f.fecha) = %s AND EXTRACT(YEAR FROM f.fecha) = %s
GROUP BY s.codigo, s.nombre
ORDER BY subtotal DESC;

-- HU21 (ocupacion) parte (a) - Minutos atendidos por médico en el periodo.
-- const: SQL_MINUTOS_ATENDIDOS
SELECT c.id_medico, SUM(t.duracion_minutos) AS minutos
FROM consulta c
         JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
WHERE (c.estado = 'EN_CURSO' OR c.estado = 'FINALIZADA')
  AND c.fecha >= %s AND c.fecha <= %s
GROUP BY c.id_medico;

-- HU21 (ocupacion) parte (b) - Franjas de trabajo por médico y día de la semana.
-- El filtro de especialidad usa un EXISTS sencillo: así un médico con dos
-- especialidades no aparece repetido (no duplica sus franjas).
-- const: SQL_FRANJAS_MEDICOS
SELECT m.identificacion, m.nombres, m.apellidos,
       h.dia, h.hora_inicio, h.hora_fin
FROM medico m
         JOIN horario h ON h.id_medico = m.identificacion
WHERE (%s = '' OR EXISTS (
          SELECT 1 FROM medico_especialidad me
          WHERE me.id_medico = m.identificacion AND me.codigo_especialidad = %s));

-- HU22 (top_servicios) - Servicios por cantidad pedida en el periodo.
-- const: SQL_TOP_SERVICIOS
SELECT s.codigo, s.nombre, SUM(ca.cantidad) AS unidades
FROM cargo ca
         JOIN consulta c ON c.codigo_consulta = ca.codigo_consulta
         JOIN servicio s ON s.codigo = ca.codigo_servicio
WHERE (%s = '' OR c.fecha >= %s) AND (%s = '' OR c.fecha <= %s)
GROUP BY s.codigo, s.nombre
ORDER BY unidades DESC
    LIMIT 10;

-- HU22 (tasa_cancelacion) parte 1 - Citas canceladas del periodo.
-- const: SQL_CANCELADAS
SELECT COUNT(*) AS total
FROM consulta
WHERE estado = 'CANCELADA'
  AND (%s = '' OR fecha >= %s) AND (%s = '' OR fecha <= %s);

-- HU22 (tasa_cancelacion) parte 2 - Todas las citas del periodo.
-- const: SQL_TOTAL_CITAS
SELECT COUNT(*) AS total
FROM consulta
WHERE (%s = '' OR fecha >= %s) AND (%s = '' OR fecha <= %s);