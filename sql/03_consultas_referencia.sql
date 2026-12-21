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