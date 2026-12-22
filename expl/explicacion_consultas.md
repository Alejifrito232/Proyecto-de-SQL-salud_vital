# Guía detallada de las consultas SQL — Salud Vital

Este documento explica **todas las consultas de la aplicación** y ofrece un ejemplo de sustentación oral para cada una. La fuente de verdad es el código vigente en `app/consultas/`: **104 constantes `SQL_*`**. El apéndice documenta otras **17 consultas auxiliares** de pruebas (`probar_todo.py` y `pruebas_unitarias/volcar.py`).

## Alcance y convenciones

- Se documentan las 104 consultas de producción, aunque alguna sentencia se reutilice en dos módulos: en ese caso se explica el propósito de cada uso.
- `sql/01_ddl.sql` crea el esquema y `sql/02_datos.sql` inserta datos de demostración; no son consultas de la aplicación. `sql/03_consultas_referencia.sql` es una copia de referencia, no una fuente adicional de funciones.
- `pruebas_unitarias/app/` es una copia histórica del código usada para comparar resultados; no se vuelven a duplicar sus sentencias.
- `%s` es un parámetro enviado por psycopg, **nunca texto concatenado**. En las explicaciones, “vacío” significa una cadena sin caracteres usada para desactivar un filtro opcional.
- `consultar()` ejecuta lecturas y `transaccion()` ejecuta escrituras relacionadas con commit/rollback. Las validaciones de Python solo deciden qué hacer según el resultado.
- La edad, el subtotal `cantidad*precio_unitario` y el total de factura se calculan, no se almacenan. El valor histórico de consulta es `costo_aplicado*(1-descuento_aplicado/100)`.

## Cómo sustentar cualquier consulta

1. Di **qué devuelve o modifica** y para qué historia de usuario sirve.
2. Nombra **las tablas y los JOIN**, luego el **WHERE**; si existe, explica el **GROUP BY**, las funciones de agregación y el **ORDER BY**.
3. Explica los **parámetros** con un ejemplo concreto y el resultado esperado.
4. Si hay Python, aclara que solo valida, agrupa para la plantilla o hace el cálculo de calendario/redondeo que no conviene llevar a SQL.


---

## 1. Pacientes — HU02

### 001. `pacientes.SQL_LISTAR` — HU02

**Propósito.** Lista pacientes y permite buscarlos por identificación o nombre.

**Lectura detallada.** El primer parámetro activa o desactiva el filtro; ILIKE con comodines busca sin distinguir mayúsculas en tres columnas y ORDER BY ordena por apellidos y nombres.

```sql
SELECT identificacion, nombres, apellidos, fecha_nacimiento, ciudad, categoria
FROM paciente
WHERE (%s = '' OR identificacion ILIKE %s OR nombres ILIKE %s OR apellidos ILIKE %s)
ORDER BY apellidos, nombres
```

**Ejemplo.** texto='rod' y los otros tres parámetros='%rod%' devuelve los pacientes cuyo id, nombres o apellidos contienen 'rod'.

**Ejemplo de sustentación.** «Lista pacientes y permite buscarlos por identificación o nombre. El primer parámetro activa o desactiva el filtro; ILIKE con comodines busca sin distinguir mayúsculas en tres columnas y ORDER BY ordena por apellidos y nombres. Como ejemplo, texto='rod' y los otros tres parámetros='%rod%' devuelve los pacientes cuyo id, nombres o apellidos contienen 'rod'.»

### 002. `pacientes.SQL_OBTENER` — HU02

**Propósito.** Obtiene un paciente por su llave primaria y calcula su edad.

**Lectura detallada.** AGE(CURRENT_DATE, fecha_nacimiento) produce el intervalo de edad y EXTRACT(YEAR) toma los años completos; no se almacena la edad.

```sql
SELECT identificacion, nombres, apellidos, fecha_nacimiento, calle, barrio,
       ciudad, categoria,
       EXTRACT(YEAR FROM AGE(CURRENT_DATE, fecha_nacimiento))::int AS edad
FROM paciente
WHERE identificacion = %s
```

**Ejemplo.** identificacion='1012345678' devuelve una sola ficha con una columna adicional llamada edad.

**Ejemplo de sustentación.** «Obtiene un paciente por su llave primaria y calcula su edad. AGE(CURRENT_DATE, fecha_nacimiento) produce el intervalo de edad y EXTRACT(YEAR) toma los años completos; no se almacena la edad. Como ejemplo, identificacion='1012345678' devuelve una sola ficha con una columna adicional llamada edad.»

### 003. `pacientes.SQL_TELEFONOS` — HU02

**Propósito.** Devuelve los teléfonos de un paciente.

**Lectura detallada.** Filtra la tabla multivaluada paciente_telefono por id_paciente y ordena el resultado alfabéticamente.

```sql
SELECT telefono
FROM paciente_telefono
WHERE id_paciente = %s
ORDER BY telefono
```

**Ejemplo.** id_paciente='1012345678' devuelve sus dos teléfonos de prueba.

**Ejemplo de sustentación.** «Devuelve los teléfonos de un paciente. Filtra la tabla multivaluada paciente_telefono por id_paciente y ordena el resultado alfabéticamente. Como ejemplo, id_paciente='1012345678' devuelve sus dos teléfonos de prueba.»

### 004. `pacientes.SQL_AFILIADO` — HU02

**Propósito.** Obtiene el número de afiliación y la aseguradora de un paciente afiliado.

**Lectura detallada.** El JOIN conecta afiliado con aseguradora mediante codigo_aseguradora=codigo para mostrar el nombre, no solamente el código.

```sql
SELECT a.numero_afiliacion, s.codigo, s.nombre AS aseguradora
FROM afiliado a
JOIN aseguradora s ON s.codigo = a.codigo_aseguradora
WHERE a.id_paciente = %s
```

**Ejemplo.** id_paciente='1012345678' devuelve AF-2019-0001 y Salud Total EPS.

**Ejemplo de sustentación.** «Obtiene el número de afiliación y la aseguradora de un paciente afiliado. El JOIN conecta afiliado con aseguradora mediante codigo_aseguradora=codigo para mostrar el nombre, no solamente el código. Como ejemplo, id_paciente='1012345678' devuelve AF-2019-0001 y Salud Total EPS.»

### 005. `pacientes.SQL_CONVENIO` — HU02

**Propósito.** Obtiene el convenio, carnet y vigencia de un paciente de categoría CONVENIO.

**Lectura detallada.** El JOIN entre paciente_convenio y convenio agrega fecha_inicio y fecha_fin a los datos del carnet.

```sql
SELECT pc.codigo_convenio, pc.codigo_carnet, cv.fecha_inicio, cv.fecha_fin
FROM paciente_convenio pc
JOIN convenio cv ON cv.codigo = pc.codigo_convenio
WHERE pc.id_paciente = %s
```

**Ejemplo.** id_paciente='1034567890' devuelve CNV01, CAR-0001 y las fechas de vigencia.

**Ejemplo de sustentación.** «Obtiene el convenio, carnet y vigencia de un paciente de categoría CONVENIO. El JOIN entre paciente_convenio y convenio agrega fecha_inicio y fecha_fin a los datos del carnet. Como ejemplo, id_paciente='1034567890' devuelve CNV01, CAR-0001 y las fechas de vigencia.»

### 006. `pacientes.SQL_INSERTAR` — HU02

**Propósito.** Inserta la fila principal de un paciente nuevo.

**Lectura detallada.** Los ocho valores llegan como parámetros en el mismo orden de las columnas; subtipo y teléfonos se guardan con otras sentencias de la misma transacción.

```sql
INSERT INTO paciente (identificacion, nombres, apellidos, fecha_nacimiento,
                      calle, barrio, ciudad, categoria)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
```

**Ejemplo.** se inserta un PARTICULAR con identificacion='TESTPAC01' y sus datos de dirección.

**Ejemplo de sustentación.** «Inserta la fila principal de un paciente nuevo. Los ocho valores llegan como parámetros en el mismo orden de las columnas; subtipo y teléfonos se guardan con otras sentencias de la misma transacción. Como ejemplo, se inserta un PARTICULAR con identificacion='TESTPAC01' y sus datos de dirección.»

### 007. `pacientes.SQL_ACTUALIZAR` — HU02

**Propósito.** Actualiza los datos editables de un paciente existente.

**Lectura detallada.** El SET asigna siete campos y el WHERE limita el cambio a la identificación indicada; la llave primaria no se modifica.

```sql
UPDATE paciente
SET nombres = %s, apellidos = %s, fecha_nacimiento = %s, calle = %s,
    barrio = %s, ciudad = %s, categoria = %s
WHERE identificacion = %s
```

**Ejemplo.** se cambia el barrio del paciente '1012345678' sin alterar su identificación.

**Ejemplo de sustentación.** «Actualiza los datos editables de un paciente existente. El SET asigna siete campos y el WHERE limita el cambio a la identificación indicada; la llave primaria no se modifica. Como ejemplo, se cambia el barrio del paciente '1012345678' sin alterar su identificación.»

### 008. `pacientes.SQL_BORRAR_AFILIADO` — HU02

**Propósito.** Elimina el subtipo AFILIADO anterior antes de guardarlo de nuevo.

**Lectura detallada.** Borra por id_paciente para evitar que queden datos de una categoría anterior al editar; si no existe la fila, no afecta ninguna.

```sql
DELETE FROM afiliado
WHERE id_paciente = %s
```

**Ejemplo.** al cambiar un paciente de AFILIADO a PARTICULAR se elimina primero su afiliación anterior.

**Ejemplo de sustentación.** «Elimina el subtipo AFILIADO anterior antes de guardarlo de nuevo. Borra por id_paciente para evitar que queden datos de una categoría anterior al editar; si no existe la fila, no afecta ninguna. Como ejemplo, al cambiar un paciente de AFILIADO a PARTICULAR se elimina primero su afiliación anterior.»

### 009. `pacientes.SQL_BORRAR_CONVENIO` — HU02

**Propósito.** Elimina el subtipo CONVENIO anterior antes del reemplazo.

**Lectura detallada.** El DELETE se limita al paciente y permite cambiar de convenio o de categoría sin conservar un carnet obsoleto.

```sql
DELETE FROM paciente_convenio
WHERE id_paciente = %s
```

**Ejemplo.** al cambiar un paciente de CONVENIO a AFILIADO se elimina su paciente_convenio anterior.

**Ejemplo de sustentación.** «Elimina el subtipo CONVENIO anterior antes del reemplazo. El DELETE se limita al paciente y permite cambiar de convenio o de categoría sin conservar un carnet obsoleto. Como ejemplo, al cambiar un paciente de CONVENIO a AFILIADO se elimina su paciente_convenio anterior.»

### 010. `pacientes.SQL_INSERTAR_TELEFONO` — HU02

**Propósito.** Agrega un teléfono a un paciente.

**Lectura detallada.** Cada llamada inserta una pareja (id_paciente, telefono), que es la llave compuesta de la tabla hija.

```sql
INSERT INTO paciente_telefono (id_paciente, telefono)
VALUES (%s, %s)
```

**Ejemplo.** se agrega ('1012345678', '300 000 0000').

**Ejemplo de sustentación.** «Agrega un teléfono a un paciente. Cada llamada inserta una pareja (id_paciente, telefono), que es la llave compuesta de la tabla hija. Como ejemplo, se agrega ('1012345678', '300 000 0000').»

### 011. `pacientes.SQL_BORRAR_TELEFONOS` — HU02

**Propósito.** Borra todos los teléfonos anteriores de un paciente.

**Lectura detallada.** Se usa antes de reinsertar la lista recibida del formulario, de modo que editar equivale a reemplazar el conjunto completo.

```sql
DELETE FROM paciente_telefono
WHERE id_paciente = %s
```

**Ejemplo.** al editar a '1012345678' se borran sus teléfonos y luego se insertan solamente los escritos en el formulario.

**Ejemplo de sustentación.** «Borra todos los teléfonos anteriores de un paciente. Se usa antes de reinsertar la lista recibida del formulario, de modo que editar equivale a reemplazar el conjunto completo. Como ejemplo, al editar a '1012345678' se borran sus teléfonos y luego se insertan solamente los escritos en el formulario.»

### 012. `pacientes.SQL_INSERTAR_AFILIADO` — HU02

**Propósito.** Inserta el subtipo AFILIADO de un paciente.

**Lectura detallada.** Guarda id_paciente, codigo_aseguradora y numero_afiliacion; la UNIQUE evita repetir esa afiliación en la misma aseguradora.

```sql
INSERT INTO afiliado (id_paciente, codigo_aseguradora, numero_afiliacion)
VALUES (%s, %s, %s)
```

**Ejemplo.** se guarda un paciente con ASEG01 y numero_afiliacion='TEST-0002'.

**Ejemplo de sustentación.** «Inserta el subtipo AFILIADO de un paciente. Guarda id_paciente, codigo_aseguradora y numero_afiliacion; la UNIQUE evita repetir esa afiliación en la misma aseguradora. Como ejemplo, se guarda un paciente con ASEG01 y numero_afiliacion='TEST-0002'.»

### 013. `pacientes.SQL_INSERTAR_CONVENIO` — HU02

**Propósito.** Inserta el subtipo CONVENIO de un paciente.

**Lectura detallada.** Relaciona al paciente con un convenio y guarda su carnet; la llave foránea exige que el convenio exista.

```sql
INSERT INTO paciente_convenio (id_paciente, codigo_convenio, codigo_carnet)
VALUES (%s, %s, %s)
```

**Ejemplo.** se guarda un paciente con CNV01 y codigo_carnet='CAR-TEST'.

**Ejemplo de sustentación.** «Inserta el subtipo CONVENIO de un paciente. Relaciona al paciente con un convenio y guarda su carnet; la llave foránea exige que el convenio exista. Como ejemplo, se guarda un paciente con CNV01 y codigo_carnet='CAR-TEST'.»

### 014. `pacientes.SQL_ELIMINAR` — HU02

**Propósito.** Elimina la fila principal de un paciente.

**Lectura detallada.** La aplicación borra antes teléfonos y subtipos; si existen consultas, la FK de consulta.id_paciente lanza ForeignKeyViolation y se revierte la transacción.

```sql
DELETE FROM paciente
WHERE identificacion = %s
```

**Ejemplo.** eliminar '1012345678' falla porque tiene citas, mientras un paciente de prueba sin citas sí se borra.

**Ejemplo de sustentación.** «Elimina la fila principal de un paciente. La aplicación borra antes teléfonos y subtipos; si existen consultas, la FK de consulta.id_paciente lanza ForeignKeyViolation y se revierte la transacción. Como ejemplo, eliminar '1012345678' falla porque tiene citas, mientras un paciente de prueba sin citas sí se borra.»

### 015. `pacientes.SQL_LISTA_ASEGURADORAS` — HU02/HU17

**Propósito.** Lista las aseguradoras para el formulario de pacientes.

**Lectura detallada.** Selecciona solamente código y nombre y los ordena por nombre para llenar el combo.

```sql
SELECT codigo, nombre
FROM aseguradora
ORDER BY nombre
```

**Ejemplo.** devuelve ASEG01 Salud Total EPS, ASEG03 Colsanitas y ASEG02 Sanitas EPS en orden alfabético.

**Ejemplo de sustentación.** «Lista las aseguradoras para el formulario de pacientes. Selecciona solamente código y nombre y los ordena por nombre para llenar el combo. Como ejemplo, devuelve ASEG01 Salud Total EPS, ASEG03 Colsanitas y ASEG02 Sanitas EPS en orden alfabético.»

### 016. `pacientes.SQL_LISTA_CONVENIOS` — HU02

**Propósito.** Lista convenios con vigencia y empresa para el formulario.

**Lectura detallada.** Une convenio con empresa por nit_empresa=nit, de modo que el combo muestre también el nombre de la empresa.

```sql
SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nombre AS empresa
FROM convenio cv
JOIN empresa e ON e.nit = cv.nit_empresa
ORDER BY cv.codigo
```

**Ejemplo.** CNV01 aparece con Textiles el Valle SAS y sus dos fechas de vigencia.

**Ejemplo de sustentación.** «Lista convenios con vigencia y empresa para el formulario. Une convenio con empresa por nit_empresa=nit, de modo que el combo muestre también el nombre de la empresa. Como ejemplo, CNV01 aparece con Textiles el Valle SAS y sus dos fechas de vigencia.»


---

## 2. Médicos y horarios — HU16

### 017. `medicos.SQL_LISTAR` — HU16

**Propósito.** Lista todos los médicos.

**Lectura detallada.** Devuelve identificación, nombres y registro profesional, ordenados por apellidos y nombres.

```sql
SELECT identificacion, nombres, apellidos, registro_medico
FROM medico
ORDER BY apellidos, nombres
```

**Ejemplo.** la primera fila es el médico cuyo apellido aparece primero alfabéticamente.

**Ejemplo de sustentación.** «Lista todos los médicos. Devuelve identificación, nombres y registro profesional, ordenados por apellidos y nombres. Como ejemplo, la primera fila es el médico cuyo apellido aparece primero alfabéticamente.»

### 018. `medicos.SQL_OBTENER` — HU16

**Propósito.** Obtiene un médico por identificación.

**Lectura detallada.** Usa la llave primaria en el WHERE, por lo que devuelve una fila o ninguna.

```sql
SELECT identificacion, nombres, apellidos, registro_medico
FROM medico
WHERE identificacion = %s
```

**Ejemplo.** identificacion='M001' devuelve a Carlos Arturo Ospina Ramirez.

**Ejemplo de sustentación.** «Obtiene un médico por identificación. Usa la llave primaria en el WHERE, por lo que devuelve una fila o ninguna. Como ejemplo, identificacion='M001' devuelve a Carlos Arturo Ospina Ramirez.»

### 019. `medicos.SQL_ESPECIALIDADES_DE` — HU16

**Propósito.** Lista las especialidades asignadas a un médico.

**Lectura detallada.** Une la tabla intermedia medico_especialidad con especialidad para mostrar el nombre de cada una.

```sql
SELECT me.codigo_especialidad, e.nombre
FROM medico_especialidad me
JOIN especialidad e ON e.codigo = me.codigo_especialidad
WHERE me.id_medico = %s
ORDER BY e.nombre
```

**Ejemplo.** id_medico='M001' devuelve Medicina General y Pediatria.

**Ejemplo de sustentación.** «Lista las especialidades asignadas a un médico. Une la tabla intermedia medico_especialidad con especialidad para mostrar el nombre de cada una. Como ejemplo, id_medico='M001' devuelve Medicina General y Pediatria.»

### 020. `medicos.SQL_TELEFONOS_DE` — HU16

**Propósito.** Devuelve los teléfonos de un médico.

**Lectura detallada.** Filtra medico_telefono por id_medico y ordena los números.

```sql
SELECT telefono
FROM medico_telefono
WHERE id_medico = %s
ORDER BY telefono
```

**Ejemplo.** id_medico='M001' devuelve sus dos teléfonos.

**Ejemplo de sustentación.** «Devuelve los teléfonos de un médico. Filtra medico_telefono por id_medico y ordena los números. Como ejemplo, id_medico='M001' devuelve sus dos teléfonos.»

### 021. `medicos.SQL_FRANJAS_DE` — HU16

**Propósito.** Devuelve las franjas horarias de un médico.

**Lectura detallada.** Selecciona consecutivo, día y horas de inicio/fin, ordenadas por día y hora; consecutivo identifica cada franja dentro del médico.

```sql
SELECT consecutivo, dia, hora_inicio, hora_fin
FROM horario
WHERE id_medico = %s
ORDER BY dia, hora_inicio
```

**Ejemplo.** id_medico='M001' devuelve sus franjas de lunes a domingo.

**Ejemplo de sustentación.** «Devuelve las franjas horarias de un médico. Selecciona consecutivo, día y horas de inicio/fin, ordenadas por día y hora; consecutivo identifica cada franja dentro del médico. Como ejemplo, id_medico='M001' devuelve sus franjas de lunes a domingo.»

### 022. `medicos.SQL_INSERTAR` — HU16

**Propósito.** Registra la fila principal de un médico nuevo.

**Lectura detallada.** Inserta identificación, nombres y registro_medico; especialidades y teléfonos se agregan en la misma transacción.

```sql
INSERT INTO medico (identificacion, nombres, apellidos, registro_medico)
VALUES (%s, %s, %s, %s)
```

**Ejemplo.** se registra 'TESTMED01' con registro_medico='TM-TEST-01'.

**Ejemplo de sustentación.** «Registra la fila principal de un médico nuevo. Inserta identificación, nombres y registro_medico; especialidades y teléfonos se agregan en la misma transacción. Como ejemplo, se registra 'TESTMED01' con registro_medico='TM-TEST-01'.»

### 023. `medicos.SQL_ACTUALIZAR` — HU16

**Propósito.** Actualiza los datos básicos de un médico.

**Lectura detallada.** Cambia nombres, apellidos y registro solamente donde coincide la identificación.

```sql
UPDATE medico
SET nombres = %s, apellidos = %s, registro_medico = %s
WHERE identificacion = %s
```

**Ejemplo.** se actualiza el registro profesional de 'M001' sin tocar sus franjas.

**Ejemplo de sustentación.** «Actualiza los datos básicos de un médico. Cambia nombres, apellidos y registro solamente donde coincide la identificación. Como ejemplo, se actualiza el registro profesional de 'M001' sin tocar sus franjas.»

### 024. `medicos.SQL_BORRAR_ESPECIALIDADES` — HU16

**Propósito.** Borra las especialidades actuales para reemplazarlas al editar.

**Lectura detallada.** El DELETE por id_medico deja limpia la relación antes de insertar las especialidades marcadas en el formulario.

```sql
DELETE FROM medico_especialidad
WHERE id_medico = %s
```

**Ejemplo.** si el médico tenía ESP01 y ahora solo tendrá ESP02, primero se eliminan todas sus asignaciones.

**Ejemplo de sustentación.** «Borra las especialidades actuales para reemplazarlas al editar. El DELETE por id_medico deja limpia la relación antes de insertar las especialidades marcadas en el formulario. Como ejemplo, si el médico tenía ESP01 y ahora solo tendrá ESP02, primero se eliminan todas sus asignaciones.»

### 025. `medicos.SQL_INSERTAR_TELEFONO` — HU16

**Propósito.** Agrega un teléfono al médico.

**Lectura detallada.** Inserta una fila en la tabla hija con la llave compuesta (id_medico, telefono).

```sql
INSERT INTO medico_telefono (id_medico, telefono)
VALUES (%s, %s)
```

**Ejemplo.** se agrega ('TESTMED01', '300 000 0000').

**Ejemplo de sustentación.** «Agrega un teléfono al médico. Inserta una fila en la tabla hija con la llave compuesta (id_medico, telefono). Como ejemplo, se agrega ('TESTMED01', '300 000 0000').»

### 026. `medicos.SQL_BORRAR_TELEFONOS` — HU16

**Propósito.** Elimina los teléfonos anteriores del médico.

**Lectura detallada.** Se ejecuta antes de reinsertar los teléfonos del formulario para reemplazar el conjunto completo.

```sql
DELETE FROM medico_telefono
WHERE id_medico = %s
```

**Ejemplo.** al editar a 'M001' se eliminan sus números antiguos antes de guardar los nuevos.

**Ejemplo de sustentación.** «Elimina los teléfonos anteriores del médico. Se ejecuta antes de reinsertar los teléfonos del formulario para reemplazar el conjunto completo. Como ejemplo, al editar a 'M001' se eliminan sus números antiguos antes de guardar los nuevos.»

### 027. `medicos.SQL_INSERTAR_ESPECIALIDAD` — HU16

**Propósito.** Asigna una especialidad a un médico.

**Lectura detallada.** Cada llamada inserta una pareja en medico_especialidad; la llave compuesta evita duplicar la misma asignación.

```sql
INSERT INTO medico_especialidad (id_medico, codigo_especialidad)
VALUES (%s, %s)
```

**Ejemplo.** se asigna ESP01 a 'TESTMED01'.

**Ejemplo de sustentación.** «Asigna una especialidad a un médico. Cada llamada inserta una pareja en medico_especialidad; la llave compuesta evita duplicar la misma asignación. Como ejemplo, se asigna ESP01 a 'TESTMED01'.»

### 028. `medicos.SQL_BORRAR_ESPECIALIDADES_POR_ID` — HU16

**Propósito.** Elimina las especialidades de un médico antes de borrarlo.

**Lectura detallada.** Aunque el texto coincide con SQL_BORRAR_ESPECIALIDADES, esta constante se usa en el flujo de eliminación para respetar el orden hijos-padre.

```sql
DELETE FROM medico_especialidad
WHERE id_medico = %s
```

**Ejemplo.** antes de eliminar 'TESTMED01' se borran sus filas en medico_especialidad.

**Ejemplo de sustentación.** «Elimina las especialidades de un médico antes de borrarlo. Aunque el texto coincide con SQL_BORRAR_ESPECIALIDADES, esta constante se usa en el flujo de eliminación para respetar el orden hijos-padre. Como ejemplo, antes de eliminar 'TESTMED01' se borran sus filas en medico_especialidad.»

### 029. `medicos.SQL_BORRAR_HORARIOS` — HU16

**Propósito.** Elimina todas las franjas de un médico antes de borrarlo.

**Lectura detallada.** Quita los registros hijos de horario para que la eliminación posterior del médico no viole esa llave foránea.

```sql
DELETE FROM horario
WHERE id_medico = %s
```

**Ejemplo.** antes de eliminar 'TESTMED01' se borran sus siete franjas de prueba.

**Ejemplo de sustentación.** «Elimina todas las franjas de un médico antes de borrarlo. Quita los registros hijos de horario para que la eliminación posterior del médico no viole esa llave foránea. Como ejemplo, antes de eliminar 'TESTMED01' se borran sus siete franjas de prueba.»

### 030. `medicos.SQL_ELIMINAR` — HU16

**Propósito.** Elimina la fila principal del médico.

**Lectura detallada.** Después de borrar horarios, teléfonos y especialidades, intenta eliminar el médico; si tiene consultas, la FK impide el borrado.

```sql
DELETE FROM medico
WHERE identificacion = %s
```

**Ejemplo.** un médico con citas no se puede eliminar, pero 'TESTMED01' sin citas sí.

**Ejemplo de sustentación.** «Elimina la fila principal del médico. Después de borrar horarios, teléfonos y especialidades, intenta eliminar el médico; si tiene consultas, la FK impide el borrado. Como ejemplo, un médico con citas no se puede eliminar, pero 'TESTMED01' sin citas sí.»

### 031. `medicos.SQL_FRANJA_CRUZADA` — HU16

**Propósito.** Detecta si una franja nueva se cruza con otra del mismo médico y día.

**Lectura detallada.** Dos intervalos se solapan cuando hora_inicio existente < hora_fin nueva y hora_inicio nueva < hora_fin existente; LIMIT 1 basta para saber que hay un cruce.

```sql
SELECT 1
FROM horario
WHERE id_medico = %s AND dia = %s
  AND hora_inicio < %s AND %s < hora_fin
LIMIT 1
```

**Ejemplo.** una franja 09:00-11:00 choca con una existente 08:00-12:00 del mismo médico y día.

**Ejemplo de sustentación.** «Detecta si una franja nueva se cruza con otra del mismo médico y día. Dos intervalos se solapan cuando hora_inicio existente < hora_fin nueva y hora_inicio nueva < hora_fin existente; LIMIT 1 basta para saber que hay un cruce. Como ejemplo, una franja 09:00-11:00 choca con una existente 08:00-12:00 del mismo médico y día.»

### 032. `medicos.SQL_INSERTAR_FRANJA` — HU16

**Propósito.** Inserta una franja asignando el siguiente consecutivo del médico.

**Lectura detallada.** INSERT...SELECT calcula COALESCE(MAX(consecutivo),0)+1 dentro de la misma sentencia y RETURNING devuelve el consecutivo asignado.

```sql
INSERT INTO horario (id_medico, consecutivo, dia, hora_inicio, hora_fin)
SELECT %s, COALESCE(MAX(consecutivo), 0) + 1, %s, %s, %s
FROM horario
WHERE id_medico = %s
RETURNING consecutivo
```

**Ejemplo.** si el máximo de 'M001' es 13, la nueva franja recibe 14; si no tiene franjas, recibe 1.

**Ejemplo de sustentación.** «Inserta una franja asignando el siguiente consecutivo del médico. INSERT...SELECT calcula COALESCE(MAX(consecutivo),0)+1 dentro de la misma sentencia y RETURNING devuelve el consecutivo asignado. Como ejemplo, si el máximo de 'M001' es 13, la nueva franja recibe 14; si no tiene franjas, recibe 1.»

### 033. `medicos.SQL_ELIMINAR_FRANJA` — HU16

**Propósito.** Elimina una franja concreta de un médico.

**Lectura detallada.** Usa la llave compuesta id_medico+consecutivo para no borrar otras franjas del mismo día.

```sql
DELETE FROM horario
WHERE id_medico = %s AND consecutivo = %s
```

**Ejemplo.** se elimina la franja consecutivo=14 de 'M001'.

**Ejemplo de sustentación.** «Elimina una franja concreta de un médico. Usa la llave compuesta id_medico+consecutivo para no borrar otras franjas del mismo día. Como ejemplo, se elimina la franja consecutivo=14 de 'M001'.»


---

## 3. Disponibilidad — HU03

### 034. `disponibilidad.SQL_DISPONIBLES` — HU03

**Propósito.** Encuentra médicos de una especialidad que cubren toda la cita y no tienen cruces.

**Lectura detallada.** El JOIN filtra la especialidad; EXISTS exige una franja con hora_inicio<=inicio y fin<=hora_fin; NOT EXISTS descarta citas PROGRAMADA/EN_CURSO solapadas. El cruce compara inicio_nuevo<fin_existente y hora_existente<fin_nuevo, usando la duración del tipo.

```sql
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
```

**Ejemplo.** para ESP01, mañana 09:00 y 60 minutos devuelve solamente médicos con franja que cubre 09:00-10:00 y sin cita en ese intervalo.

**Ejemplo de sustentación.** «Primero filtro los médicos por especialidad. Después EXISTS deja solamente los que trabajan durante todo el intervalo pedido y NOT EXISTS elimina los que tienen una cita activa que se solape. Por ejemplo, para mañana a las 9 con una hora de duración, la consulta devuelve los médicos realmente libres entre 9 y 10.»


---

## 4. Citas — HU07 a HU10 y HU19

### 035. `citas.SQL_INSERCION` — HU07/HU10

**Propósito.** Inserta una cita y devuelve su código generado.

**Lectura detallada.** Los diez parámetros llenan fecha, hora, estado, turno, llegada, valores históricos y relaciones; RETURNING evita una segunda consulta para conocer codigo_consulta.

```sql
INSERT INTO consulta (fecha, hora, estado, numero_turno, hora_llegada,
                      descuento_aplicado, costo_aplicado,
                      id_paciente, id_medico, codigo_tipo)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
RETURNING codigo_consulta
```

**Ejemplo.** agendar crea una fila PROGRAMADA con turno y llegada NULL, y asignar_turno crea una EN_CURSO con esos valores.

**Ejemplo de sustentación.** «Inserta una cita y devuelve su código generado. Los diez parámetros llenan fecha, hora, estado, turno, llegada, valores históricos y relaciones; RETURNING evita una segunda consulta para conocer codigo_consulta. Como ejemplo, agendar crea una fila PROGRAMADA con turno y llegada NULL, y asignar_turno crea una EN_CURSO con esos valores.»

### 036. `citas.SQL_OBTENER` — HU07 a HU12

**Propósito.** Obtiene todos los datos de una cita por código.

**Lectura detallada.** Filtra por la llave codigo_consulta y devuelve también costo_aplicado y descuento_aplicado para validaciones y facturación.

```sql
SELECT codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada,
       descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo
FROM consulta
WHERE codigo_consulta = %s
```

**Ejemplo.** codigo=1 devuelve la primera consulta FINALIZADA del conjunto de datos.

**Ejemplo de sustentación.** «Obtiene todos los datos de una cita por código. Filtra por la llave codigo_consulta y devuelve también costo_aplicado y descuento_aplicado para validaciones y facturación. Como ejemplo, codigo=1 devuelve la primera consulta FINALIZADA del conjunto de datos.»

### 037. `citas.SQL_PROGRAMADAS` — HU08

**Propósito.** Lista citas PROGRAMADA desde hoy con nombres de paciente y médico.

**Lectura detallada.** Los dos JOIN convierten los identificadores en nombres completos; el WHERE limita por estado y fecha>=hoy y ORDER BY presenta primero las próximas.

```sql
SELECT c.codigo_consulta, c.fecha, c.hora, c.id_paciente, c.id_medico,
       c.codigo_tipo, c.estado,
       p.nombres || ' ' || p.apellidos AS paciente,
       m.nombres || ' ' || m.apellidos AS medico
FROM consulta c
JOIN paciente p ON p.identificacion = c.id_paciente
JOIN medico m ON m.identificacion = c.id_medico
WHERE c.estado = 'PROGRAMADA' AND c.fecha >= %s
ORDER BY c.fecha, c.hora
```

**Ejemplo.** devuelve las citas 28 y 29 de hoy y después las futuras, sin incluir canceladas ni finalizadas.

**Ejemplo de sustentación.** «Lista citas PROGRAMADA desde hoy con nombres de paciente y médico. Los dos JOIN convierten los identificadores en nombres completos; el WHERE limita por estado y fecha>=hoy y ORDER BY presenta primero las próximas. Como ejemplo, devuelve las citas 28 y 29 de hoy y después las futuras, sin incluir canceladas ni finalizadas.»

### 038. `citas.SQL_EN_CURSO` — HU11/HU12

**Propósito.** Lista las citas EN_CURSO con nombres de paciente y médico.

**Lectura detallada.** Filtra únicamente EN_CURSO, une paciente y médico para la pantalla y ordena por código descendente.

```sql
SELECT c.codigo_consulta, c.fecha, c.hora, c.id_paciente, c.id_medico,
       c.codigo_tipo, c.numero_turno,
       p.nombres || ' ' || p.apellidos AS paciente,
       m.nombres || ' ' || m.apellidos AS medico
FROM consulta c
JOIN paciente p ON p.identificacion = c.id_paciente
JOIN medico m ON m.identificacion = c.id_medico
WHERE c.estado = 'EN_CURSO'
ORDER BY c.codigo_consulta DESC
```

**Ejemplo.** las citas 23 a 27 del conjunto inicial aparecen disponibles para cargar servicios o facturar.

**Ejemplo de sustentación.** «Lista las citas EN_CURSO con nombres de paciente y médico. Filtra únicamente EN_CURSO, une paciente y médico para la pantalla y ordena por código descendente. Como ejemplo, las citas 23 a 27 del conjunto inicial aparecen disponibles para cargar servicios o facturar.»

### 039. `citas.SQL_CANCELAR` — HU08

**Propósito.** Cancela una cita sin borrarla.

**Lectura detallada.** El UPDATE cambia únicamente estado a CANCELADA para el código indicado; Python verifica antes que esté PROGRAMADA.

```sql
UPDATE consulta
SET estado = 'CANCELADA'
WHERE codigo_consulta = %s
```

**Ejemplo.** cancelar la cita 28 conserva su fila pero ya no bloquea disponibilidad.

**Ejemplo de sustentación.** «Cancela una cita sin borrarla. El UPDATE cambia únicamente estado a CANCELADA para el código indicado; Python verifica antes que esté PROGRAMADA. Como ejemplo, cancelar la cita 28 conserva su fila pero ya no bloquea disponibilidad.»

### 040. `citas.SQL_LLEGADA` — HU09

**Propósito.** Registra la hora de llegada y pasa la cita a EN_CURSO.

**Lectura detallada.** Un solo UPDATE escribe hora_llegada y estado para el código; la aplicación solo la llama para citas PROGRAMADA.

```sql
UPDATE consulta
SET estado = 'EN_CURSO', hora_llegada = %s
WHERE codigo_consulta = %s
```

**Ejemplo.** al confirmar la cita 28 se guarda la hora actual y queda EN_CURSO.

**Ejemplo de sustentación.** «Registra la hora de llegada y pasa la cita a EN_CURSO. Un solo UPDATE escribe hora_llegada y estado para el código; la aplicación solo la llama para citas PROGRAMADA. Como ejemplo, al confirmar la cita 28 se guarda la hora actual y queda EN_CURSO.»

### 041. `citas.SQL_CITAS_PACIENTE_HOY` — HU09

**Propósito.** Busca las citas PROGRAMADA de un paciente en la fecha actual.

**Lectura detallada.** Filtra paciente, fecha y estado; une tipo_consulta y medico para mostrar el tipo y el nombre del médico.

```sql
SELECT c.codigo_consulta, c.fecha, c.hora, c.id_medico, t.nombre AS tipo,
       m.nombres || ' ' || m.apellidos AS medico
FROM consulta c
JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
JOIN medico m ON m.identificacion = c.id_medico
WHERE c.id_paciente = %s AND c.fecha = %s AND c.estado = 'PROGRAMADA'
ORDER BY c.hora
```

**Ejemplo.** para el paciente de la cita 28 y CURRENT_DATE devuelve esa cita y no sus citas futuras.

**Ejemplo de sustentación.** «Busca las citas PROGRAMADA de un paciente en la fecha actual. Filtra paciente, fecha y estado; une tipo_consulta y medico para mostrar el tipo y el nombre del médico. Como ejemplo, para el paciente de la cita 28 y CURRENT_DATE devuelve esa cita y no sus citas futuras.»

### 042. `citas.SQL_MAX_TURNO` — HU10

**Propósito.** Obtiene el último número de turno usado en una fecha.

**Lectura detallada.** MAX(numero_turno) busca el mayor y COALESCE lo cambia a 0 si no hay turnos; Python suma 1 para asignar el siguiente.

```sql
SELECT COALESCE(MAX(numero_turno), 0) AS ultimo
FROM consulta
WHERE fecha = %s
```

**Ejemplo.** si hoy el máximo es 2, el próximo turno sin cita es 3; si no hay filas, empieza en 1.

**Ejemplo de sustentación.** «Obtiene el último número de turno usado en una fecha. MAX(numero_turno) busca el mayor y COALESCE lo cambia a 0 si no hay turnos; Python suma 1 para asignar el siguiente. Como ejemplo, si hoy el máximo es 2, el próximo turno sin cita es 3; si no hay filas, empieza en 1.»

### 043. `citas.SQL_FRANJA_CABE` — HU07/HU10

**Propósito.** Cuenta las franjas del médico ese día y en cuántas cabe la cita completa.

**Lectura detallada.** COUNT(*) da el total del día y SUM(CASE...) cuenta solo franjas con hora_inicio<=inicio y fin<=hora_fin. total=0 significa que no trabaja; caben=0, que la hora queda fuera.

```sql
SELECT COUNT(*) AS total,
       COALESCE(SUM(CASE WHEN hora_inicio <= %s AND %s <= hora_fin
                         THEN 1 ELSE 0 END), 0) AS caben
FROM horario
WHERE id_medico = %s AND dia = %s
```

**Ejemplo.** para M003 el martes devuelve total=0; para una hora 19:00 con franjas hasta 18:00 devuelve total>0 y caben=0.

**Ejemplo de sustentación.** «Cuenta las franjas del médico ese día y en cuántas cabe la cita completa. COUNT(*) da el total del día y SUM(CASE...) cuenta solo franjas con hora_inicio<=inicio y fin<=hora_fin. total=0 significa que no trabaja; caben=0, que la hora queda fuera. Como ejemplo, para M003 el martes devuelve total=0; para una hora 19:00 con franjas hasta 18:00 devuelve total>0 y caben=0.»

### 044. `citas.SQL_CITA_CRUZADA` — HU07/HU10

**Propósito.** Detecta una cita activa del médico que se cruce con el intervalo nuevo.

**Lectura detallada.** Une tipo_consulta para conocer la duración y aplica la condición de solapamiento: inicio_nuevo < hora+duracion y hora < fin_nuevo. LIMIT 1 basta para rechazar.

```sql
SELECT 1
FROM consulta c
JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
WHERE c.id_medico = %s AND c.fecha = %s
  AND (c.estado = 'PROGRAMADA' OR c.estado = 'EN_CURSO')
  AND %s < c.hora + make_interval(mins => t.duracion_minutos)
  AND c.hora < %s
LIMIT 1
```

**Ejemplo.** agendar la misma fecha, médico y hora de una cita PROGRAMADA devuelve una fila y la aplicación rechaza el duplicado.

**Ejemplo de sustentación.** «Detecta una cita activa del médico que se cruce con el intervalo nuevo. Une tipo_consulta para conocer la duración y aplica la condición de solapamiento: inicio_nuevo < hora+duracion y hora < fin_nuevo. LIMIT 1 basta para rechazar. Como ejemplo, agendar la misma fecha, médico y hora de una cita PROGRAMADA devuelve una fila y la aplicación rechaza el duplicado.»

### 045. `citas.SQL_LISTA_MEDICOS` — HU07/HU10

**Propósito.** Lista médicos para los combos de citas.

**Lectura detallada.** Selecciona id, nombres y apellidos, ordenados alfabéticamente.

```sql
SELECT identificacion, nombres, apellidos
FROM medico
ORDER BY apellidos, nombres
```

**Ejemplo.** el combo muestra apellidos y nombres pero guarda la identificación del médico elegido.

**Ejemplo de sustentación.** «Lista médicos para los combos de citas. Selecciona id, nombres y apellidos, ordenados alfabéticamente. Como ejemplo, el combo muestra apellidos y nombres pero guarda la identificación del médico elegido.»

### 046. `citas.SQL_CITAS_DE_PACIENTE` — HU19

**Propósito.** Devuelve el historial de un paciente con filtros opcionales de fechas y estado.

**Lectura detallada.** Cada pareja de parámetros (texto vacío OR condición) activa el filtro solo si llega un valor; los JOIN agregan tipo y médico y el ORDER BY muestra primero las citas recientes.

```sql
SELECT c.codigo_consulta, c.fecha, c.hora, c.estado, c.numero_turno,
       c.id_medico, t.nombre AS tipo,
       m.nombres || ' ' || m.apellidos AS medico
FROM consulta c
JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
JOIN medico m ON m.identificacion = c.id_medico
WHERE c.id_paciente = %s
  AND (%s = '' OR c.fecha >= %s)
  AND (%s = '' OR c.fecha <= %s)
  AND (%s = '' OR c.estado = %s)
ORDER BY c.fecha DESC, c.hora DESC
```

**Ejemplo.** paciente='1012345678', desde=hace 30 días, hasta=hoy y estado='' devuelve todos sus estados dentro de ese rango.

**Ejemplo de sustentación.** «Devuelve el historial de un paciente con filtros opcionales de fechas y estado. Cada pareja de parámetros (texto vacío OR condición) activa el filtro solo si llega un valor; los JOIN agregan tipo y médico y el ORDER BY muestra primero las citas recientes. Como ejemplo, paciente='1012345678', desde=hace 30 días, hasta=hoy y estado='' devuelve todos sus estados dentro de ese rango.»

### 047. `citas.SQL_MAPA_PACIENTES` — Apoyo

**Propósito.** Obtiene id y nombres de todos los pacientes para construir un mapa.

**Lectura detallada.** No filtra ni agrupa; Python convierte las filas en un diccionario identificacion→nombre completo para las pantallas que lo necesiten.

```sql
SELECT identificacion, nombres, apellidos
FROM paciente
```

**Ejemplo.** la fila de '1012345678' permite mostrar 'Maria Fernanda Rodriguez Paz' en lugar de solo el id.

**Ejemplo de sustentación.** «Obtiene id y nombres de todos los pacientes para construir un mapa. No filtra ni agrupa; Python convierte las filas en un diccionario identificacion→nombre completo para las pantallas que lo necesiten. Como ejemplo, la fila de '1012345678' permite mostrar 'Maria Fernanda Rodriguez Paz' en lugar de solo el id.»


---

## 5. Catálogos — HU04, HU14 y HU17

### 048. `catalogos.SQL_COSTOS` — HU04/HU14/HU17

**Propósito.** Lista tipos de consulta con costo y duración.

**Lectura detallada.** Lee el catálogo completo y ordena por nombre; se reutiliza para tarifas, formularios y duración de citas.

```sql
SELECT codigo, nombre, costo, duracion_minutos
FROM tipo_consulta
ORDER BY nombre
```

**Ejemplo.** TC01 General muestra costo 45000 y duracion_minutos 30.

**Ejemplo de sustentación.** «Lista tipos de consulta con costo y duración. Lee el catálogo completo y ordena por nombre; se reutiliza para tarifas, formularios y duración de citas. Como ejemplo, TC01 General muestra costo 45000 y duracion_minutos 30.»

### 049. `catalogos.SQL_TIPO_POR_CODIGO` — HU04/HU07

**Propósito.** Obtiene un tipo de consulta por código.

**Lectura detallada.** El WHERE por llave primaria devuelve una fila con tarifa y duración, necesarias al agendar y calcular costos.

```sql
SELECT codigo, nombre, costo, duracion_minutos
FROM tipo_consulta
WHERE codigo = %s
```

**Ejemplo.** codigo='TC01' devuelve General, 45000 y 30 minutos.

**Ejemplo de sustentación.** «Obtiene un tipo de consulta por código. El WHERE por llave primaria devuelve una fila con tarifa y duración, necesarias al agendar y calcular costos. Como ejemplo, codigo='TC01' devuelve General, 45000 y 30 minutos.»

### 050. `catalogos.SQL_ACTUALIZAR_TIPO` — HU14/HU17

**Propósito.** Modifica nombre, costo y duración de un tipo de consulta.

**Lectura detallada.** Actualiza solo el catálogo según codigo; las consultas anteriores conservan su costo_aplicado histórico.

```sql
UPDATE tipo_consulta
SET nombre = %s, costo = %s, duracion_minutos = %s
WHERE codigo = %s
```

**Ejemplo.** cambiar TC01 de 45000 a 46000 no modifica las facturas ya emitidas.

**Ejemplo de sustentación.** «Modifica nombre, costo y duración de un tipo de consulta. Actualiza solo el catálogo según codigo; las consultas anteriores conservan su costo_aplicado histórico. Como ejemplo, cambiar TC01 de 45000 a 46000 no modifica las facturas ya emitidas.»

### 051. `catalogos.SQL_INSERTAR_TIPO` — HU17

**Propósito.** Crea un tipo de consulta.

**Lectura detallada.** Inserta código, nombre, costo y duración; los CHECK exigen costo y duración positivos.

```sql
INSERT INTO tipo_consulta (codigo, nombre, costo, duracion_minutos)
VALUES (%s, %s, %s, %s)
```

**Ejemplo.** se crea TC99 con un costo y duración de prueba.

**Ejemplo de sustentación.** «Crea un tipo de consulta. Inserta código, nombre, costo y duración; los CHECK exigen costo y duración positivos. Como ejemplo, se crea TC99 con un costo y duración de prueba.»

### 052. `catalogos.SQL_ELIMINAR_TIPO` — HU17

**Propósito.** Elimina un tipo de consulta si no está en uso.

**Lectura detallada.** El DELETE por código depende de las FK de consulta y descuento_convenio para impedir borrar registros referenciados.

```sql
DELETE FROM tipo_consulta
WHERE codigo = %s
```

**Ejemplo.** eliminar TC01 falla si ya existen consultas de ese tipo.

**Ejemplo de sustentación.** «Elimina un tipo de consulta si no está en uso. El DELETE por código depende de las FK de consulta y descuento_convenio para impedir borrar registros referenciados. Como ejemplo, eliminar TC01 falla si ya existen consultas de ese tipo.»

### 053. `catalogos.SQL_LISTAR_ASEGURADORAS` — HU17

**Propósito.** Lista el catálogo de aseguradoras.

**Lectura detallada.** Devuelve código y nombre ordenados alfabéticamente.

```sql
SELECT codigo, nombre
FROM aseguradora
ORDER BY nombre
```

**Ejemplo.** devuelve las tres aseguradoras de prueba.

**Ejemplo de sustentación.** «Lista el catálogo de aseguradoras. Devuelve código y nombre ordenados alfabéticamente. Como ejemplo, devuelve las tres aseguradoras de prueba.»

### 054. `catalogos.SQL_INSERTAR_ASEGURADORA` — HU17

**Propósito.** Crea una aseguradora.

**Lectura detallada.** Inserta código y nombre; la PK y la UNIQUE de nombre rechazan duplicados.

```sql
INSERT INTO aseguradora (codigo, nombre)
VALUES (%s, %s)
```

**Ejemplo.** se inserta ASEG99 con un nombre nuevo.

**Ejemplo de sustentación.** «Crea una aseguradora. Inserta código y nombre; la PK y la UNIQUE de nombre rechazan duplicados. Como ejemplo, se inserta ASEG99 con un nombre nuevo.»

### 055. `catalogos.SQL_ACTUALIZAR_ASEGURADORA` — HU17

**Propósito.** Cambia el nombre de una aseguradora.

**Lectura detallada.** Actualiza únicamente nombre donde coincide el código.

```sql
UPDATE aseguradora
SET nombre = %s
WHERE codigo = %s
```

**Ejemplo.** cambia el nombre de ASEG99 sin modificar su código.

**Ejemplo de sustentación.** «Cambia el nombre de una aseguradora. Actualiza únicamente nombre donde coincide el código. Como ejemplo, cambia el nombre de ASEG99 sin modificar su código.»

### 056. `catalogos.SQL_ELIMINAR_ASEGURADORA` — HU17

**Propósito.** Elimina una aseguradora no referenciada.

**Lectura detallada.** La FK de afiliado.codigo_aseguradora impide borrarla si tiene afiliados.

```sql
DELETE FROM aseguradora
WHERE codigo = %s
```

**Ejemplo.** ASEG99 sin afiliados se elimina; ASEG01 con afiliados no.

**Ejemplo de sustentación.** «Elimina una aseguradora no referenciada. La FK de afiliado.codigo_aseguradora impide borrarla si tiene afiliados. Como ejemplo, ASEG99 sin afiliados se elimina; ASEG01 con afiliados no.»

### 057. `catalogos.SQL_LISTAR_ESPECIALIDADES` — HU16/HU17

**Propósito.** Lista especialidades.

**Lectura detallada.** Devuelve código y nombre en orden alfabético para catálogos y formularios.

```sql
SELECT codigo, nombre
FROM especialidad
ORDER BY nombre
```

**Ejemplo.** Cardiologia aparece como ESP02.

**Ejemplo de sustentación.** «Lista especialidades. Devuelve código y nombre en orden alfabético para catálogos y formularios. Como ejemplo, Cardiologia aparece como ESP02.»

### 058. `catalogos.SQL_INSERTAR_ESPECIALIDAD` — HU17

**Propósito.** Crea una especialidad.

**Lectura detallada.** Inserta código y nombre con valores parametrizados.

```sql
INSERT INTO especialidad (codigo, nombre)
VALUES (%s, %s)
```

**Ejemplo.** se crea ESPTEST llamada Especialidad de Prueba.

**Ejemplo de sustentación.** «Crea una especialidad. Inserta código y nombre con valores parametrizados. Como ejemplo, se crea ESPTEST llamada Especialidad de Prueba.»

### 059. `catalogos.SQL_ACTUALIZAR_ESPECIALIDAD` — HU17

**Propósito.** Cambia el nombre de una especialidad.

**Lectura detallada.** Actualiza nombre únicamente para el código indicado.

```sql
UPDATE especialidad
SET nombre = %s
WHERE codigo = %s
```

**Ejemplo.** renombra ESPTEST sin cambiar sus asignaciones a médicos.

**Ejemplo de sustentación.** «Cambia el nombre de una especialidad. Actualiza nombre únicamente para el código indicado. Como ejemplo, renombra ESPTEST sin cambiar sus asignaciones a médicos.»

### 060. `catalogos.SQL_ELIMINAR_ESPECIALIDAD` — HU17

**Propósito.** Elimina una especialidad no utilizada.

**Lectura detallada.** La FK de medico_especialidad impide borrarla si algún médico la tiene.

```sql
DELETE FROM especialidad
WHERE codigo = %s
```

**Ejemplo.** ESPTEST sin médicos se borra; ESP01 con médicos no.

**Ejemplo de sustentación.** «Elimina una especialidad no utilizada. La FK de medico_especialidad impide borrarla si algún médico la tiene. Como ejemplo, ESPTEST sin médicos se borra; ESP01 con médicos no.»

### 061. `catalogos.SQL_LISTAR_SERVICIOS` — HU11/HU17/HU18

**Propósito.** Lista servicios adicionales con costo.

**Lectura detallada.** Selecciona código, nombre y costo y los ordena por nombre.

```sql
SELECT codigo, nombre, costo
FROM servicio
ORDER BY nombre
```

**Ejemplo.** Laboratorio clinico aparece con costo 25000.

**Ejemplo de sustentación.** «Lista servicios adicionales con costo. Selecciona código, nombre y costo y los ordena por nombre. Como ejemplo, Laboratorio clinico aparece con costo 25000.»

### 062. `catalogos.SQL_SERVICIO_POR_CODIGO` — HU11

**Propósito.** Obtiene un servicio por código para conocer su costo actual.

**Lectura detallada.** Filtra por llave primaria y devuelve el costo que se copiará como precio_unitario histórico del cargo.

```sql
SELECT codigo, nombre, costo
FROM servicio
WHERE codigo = %s
```

**Ejemplo.** codigo='SV01' devuelve Laboratorio clinico y 25000.

**Ejemplo de sustentación.** «Obtiene un servicio por código para conocer su costo actual. Filtra por llave primaria y devuelve el costo que se copiará como precio_unitario histórico del cargo. Como ejemplo, codigo='SV01' devuelve Laboratorio clinico y 25000.»

### 063. `catalogos.SQL_INSERTAR_SERVICIO` — HU17

**Propósito.** Crea un servicio adicional.

**Lectura detallada.** Inserta código, nombre y costo; el CHECK exige costo positivo.

```sql
INSERT INTO servicio (codigo, nombre, costo)
VALUES (%s, %s, %s)
```

**Ejemplo.** se inserta SV99 con costo 10000.

**Ejemplo de sustentación.** «Crea un servicio adicional. Inserta código, nombre y costo; el CHECK exige costo positivo. Como ejemplo, se inserta SV99 con costo 10000.»

### 064. `catalogos.SQL_ACTUALIZAR_SERVICIO` — HU17

**Propósito.** Actualiza nombre y costo de un servicio.

**Lectura detallada.** Modifica el catálogo por código sin alterar los precios_unitarios ya guardados en cargos.

```sql
UPDATE servicio
SET nombre = %s, costo = %s
WHERE codigo = %s
```

**Ejemplo.** subir SV99 a 12000 no cambia cargos anteriores.

**Ejemplo de sustentación.** «Actualiza nombre y costo de un servicio. Modifica el catálogo por código sin alterar los precios_unitarios ya guardados en cargos. Como ejemplo, subir SV99 a 12000 no cambia cargos anteriores.»

### 065. `catalogos.SQL_ELIMINAR_SERVICIO` — HU17

**Propósito.** Elimina un servicio no referenciado.

**Lectura detallada.** La FK de cargo.codigo_servicio impide borrarlo si ya fue cargado.

```sql
DELETE FROM servicio
WHERE codigo = %s
```

**Ejemplo.** SV99 sin cargos se elimina; SV01 con cargos no.

**Ejemplo de sustentación.** «Elimina un servicio no referenciado. La FK de cargo.codigo_servicio impide borrarlo si ya fue cargado. Como ejemplo, SV99 sin cargos se elimina; SV01 con cargos no.»

### 066. `catalogos.SQL_LISTAR_EMPRESAS` — HU15/HU17

**Propósito.** Lista empresas para catálogos y convenios.

**Lectura detallada.** Devuelve nit y nombre ordenados alfabéticamente.

```sql
SELECT nit, nombre
FROM empresa
ORDER BY nombre
```

**Ejemplo.** Textiles el Valle SAS aparece con nit 900123456-7.

**Ejemplo de sustentación.** «Lista empresas para catálogos y convenios. Devuelve nit y nombre ordenados alfabéticamente. Como ejemplo, Textiles el Valle SAS aparece con nit 900123456-7.»

### 067. `catalogos.SQL_TELEFONOS_EMPRESA` — HU17

**Propósito.** Lista los teléfonos de una empresa.

**Lectura detallada.** Filtra la tabla hija empresa_telefono por nit y ordena los números.

```sql
SELECT telefono
FROM empresa_telefono
WHERE nit = %s
ORDER BY telefono
```

**Ejemplo.** nit='900123456-7' devuelve los dos teléfonos de Textiles el Valle.

**Ejemplo de sustentación.** «Lista los teléfonos de una empresa. Filtra la tabla hija empresa_telefono por nit y ordena los números. Como ejemplo, nit='900123456-7' devuelve los dos teléfonos de Textiles el Valle.»

### 068. `catalogos.SQL_INSERTAR_EMPRESA` — HU17

**Propósito.** Crea una empresa.

**Lectura detallada.** Inserta nit y nombre; sus teléfonos se agregan en la misma transacción.

```sql
INSERT INTO empresa (nit, nombre)
VALUES (%s, %s)
```

**Ejemplo.** se registra una empresa de prueba con su NIT.

**Ejemplo de sustentación.** «Crea una empresa. Inserta nit y nombre; sus teléfonos se agregan en la misma transacción. Como ejemplo, se registra una empresa de prueba con su NIT.»

### 069. `catalogos.SQL_ACTUALIZAR_EMPRESA` — HU17

**Propósito.** Cambia el nombre de una empresa.

**Lectura detallada.** Actualiza el nombre según el NIT sin modificar los convenios asociados.

```sql
UPDATE empresa
SET nombre = %s
WHERE nit = %s
```

**Ejemplo.** renombra la empresa de prueba manteniendo su NIT.

**Ejemplo de sustentación.** «Cambia el nombre de una empresa. Actualiza el nombre según el NIT sin modificar los convenios asociados. Como ejemplo, renombra la empresa de prueba manteniendo su NIT.»

### 070. `catalogos.SQL_INSERTAR_TELEFONO_EMPRESA` — HU17

**Propósito.** Agrega un teléfono a una empresa.

**Lectura detallada.** Inserta la pareja nit+telefono en la tabla hija y se repite por cada número del formulario.

```sql
INSERT INTO empresa_telefono (nit, telefono)
VALUES (%s, %s)
```

**Ejemplo.** se agrega un segundo teléfono a la empresa de prueba.

**Ejemplo de sustentación.** «Agrega un teléfono a una empresa. Inserta la pareja nit+telefono en la tabla hija y se repite por cada número del formulario. Como ejemplo, se agrega un segundo teléfono a la empresa de prueba.»

### 071. `catalogos.SQL_ELIMINAR_TELEFONOS_EMPRESA` — HU17

**Propósito.** Borra los teléfonos de una empresa.

**Lectura detallada.** Se usa para reemplazar la lista al editar o para eliminar los hijos antes de borrar la empresa.

```sql
DELETE FROM empresa_telefono
WHERE nit = %s
```

**Ejemplo.** al actualizar la empresa se borran sus teléfonos y se insertan los nuevos.

**Ejemplo de sustentación.** «Borra los teléfonos de una empresa. Se usa para reemplazar la lista al editar o para eliminar los hijos antes de borrar la empresa. Como ejemplo, al actualizar la empresa se borran sus teléfonos y se insertan los nuevos.»

### 072. `catalogos.SQL_ELIMINAR_EMPRESA` — HU17

**Propósito.** Elimina una empresa sin convenios.

**Lectura detallada.** Después de borrar teléfonos, intenta eliminar la empresa; la FK de convenio.nit_empresa impide borrarla si tiene convenios.

```sql
DELETE FROM empresa
WHERE nit = %s
```

**Ejemplo.** una empresa sin convenios se borra; Textiles el Valle con CNV01 no.

**Ejemplo de sustentación.** «Elimina una empresa sin convenios. Después de borrar teléfonos, intenta eliminar la empresa; la FK de convenio.nit_empresa impide borrarla si tiene convenios. Como ejemplo, una empresa sin convenios se borra; Textiles el Valle con CNV01 no.»


---

## 6. Convenios — HU05 y HU15

### 073. `convenios.SQL_BUSCAR` — HU05/HU15

**Propósito.** Busca convenios por código o nombre de empresa.

**Lectura detallada.** Une convenio y empresa; el primer parámetro habilita el filtro y los otros dos aplican ILIKE con comodines a código y empresa.

```sql
SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nit, e.nombre AS empresa
FROM convenio cv
JOIN empresa e ON e.nit = cv.nit_empresa
WHERE (%s = '' OR cv.codigo ILIKE %s OR e.nombre ILIKE %s)
ORDER BY cv.codigo
```

**Ejemplo.** texto='Textiles' y patrón='%Textiles%' devuelve CNV01; texto='' devuelve todos.

**Ejemplo de sustentación.** «Busca convenios por código o nombre de empresa. Une convenio y empresa; el primer parámetro habilita el filtro y los otros dos aplican ILIKE con comodines a código y empresa. Como ejemplo, texto='Textiles' y patrón='%Textiles%' devuelve CNV01; texto='' devuelve todos.»

### 074. `convenios.SQL_DETALLE` — HU05/HU15

**Propósito.** Obtiene un convenio concreto con su empresa.

**Lectura detallada.** Filtra por código y usa JOIN para agregar nit y nombre de la empresa.

```sql
SELECT cv.codigo, cv.fecha_inicio, cv.fecha_fin, e.nit, e.nombre AS empresa
FROM convenio cv
JOIN empresa e ON e.nit = cv.nit_empresa
WHERE cv.codigo = %s
```

**Ejemplo.** codigo='CNV01' devuelve una fila con Textiles el Valle SAS.

**Ejemplo de sustentación.** «Obtiene un convenio concreto con su empresa. Filtra por código y usa JOIN para agregar nit y nombre de la empresa. Como ejemplo, codigo='CNV01' devuelve una fila con Textiles el Valle SAS.»

### 075. `convenios.SQL_DESCUENTOS` — HU05/HU15

**Propósito.** Lista los descuentos de un convenio por tipo de consulta.

**Lectura detallada.** Une descuento_convenio con tipo_consulta para mostrar el nombre del tipo y ordena por ese nombre.

```sql
SELECT dc.codigo_tipo, t.nombre AS tipo, dc.porcentaje
FROM descuento_convenio dc
JOIN tipo_consulta t ON t.codigo = dc.codigo_tipo
WHERE dc.codigo_convenio = %s
ORDER BY t.nombre
```

**Ejemplo.** CNV01 devuelve General 15%, Especializada 20% y Odontologica 10%.

**Ejemplo de sustentación.** «Lista los descuentos de un convenio por tipo de consulta. Une descuento_convenio con tipo_consulta para mostrar el nombre del tipo y ordena por ese nombre. Como ejemplo, CNV01 devuelve General 15%, Especializada 20% y Odontologica 10%.»

### 076. `convenios.SQL_BENEFICIOS` — HU05/HU15

**Propósito.** Lista los beneficios textuales de un convenio.

**Lectura detallada.** Filtra convenio_beneficio por código y ordena alfabéticamente los textos.

```sql
SELECT beneficio
FROM convenio_beneficio
WHERE codigo_convenio = %s
ORDER BY beneficio
```

**Ejemplo.** CNV01 devuelve sus tres beneficios pactados.

**Ejemplo de sustentación.** «Lista los beneficios textuales de un convenio. Filtra convenio_beneficio por código y ordena alfabéticamente los textos. Como ejemplo, CNV01 devuelve sus tres beneficios pactados.»

### 077. `convenios.SQL_DESCUENTO_VIGENTE` — HU05/HU06/HU07/HU10

**Propósito.** Obtiene el porcentaje de descuento aplicable a un paciente y tipo en una fecha.

**Lectura detallada.** Une paciente_convenio→convenio→descuento_convenio y exige codigo_tipo y fecha_inicio<=fecha<=fecha_fin; si no devuelve fila, Python usa 0.

```sql
SELECT dc.porcentaje
FROM paciente_convenio pc
JOIN convenio cv ON cv.codigo = pc.codigo_convenio
JOIN descuento_convenio dc ON dc.codigo_convenio = pc.codigo_convenio
WHERE pc.id_paciente = %s
  AND dc.codigo_tipo = %s
  AND cv.fecha_inicio <= %s
  AND cv.fecha_fin >= %s
```

**Ejemplo.** paciente='1034567890', tipo='TC01' y una fecha dentro de CNV01 devuelve 15; fuera de vigencia no devuelve filas.

**Ejemplo de sustentación.** «Obtiene el porcentaje de descuento aplicable a un paciente y tipo en una fecha. Une paciente_convenio→convenio→descuento_convenio y exige codigo_tipo y fecha_inicio<=fecha<=fecha_fin; si no devuelve fila, Python usa 0. Como ejemplo, paciente='1034567890', tipo='TC01' y una fecha dentro de CNV01 devuelve 15; fuera de vigencia no devuelve filas.»

### 078. `convenios.SQL_INSERTAR` — HU15

**Propósito.** Crea un convenio con empresa y vigencia.

**Lectura detallada.** Inserta código, NIT y dos fechas; el CHECK exige fecha_fin>=fecha_inicio y la FK exige que la empresa exista.

```sql
INSERT INTO convenio (codigo, nit_empresa, fecha_inicio, fecha_fin)
VALUES (%s, %s, %s, %s)
```

**Ejemplo.** se crea CNV99 para Textiles el Valle con un rango de fechas válido.

**Ejemplo de sustentación.** «Crea un convenio con empresa y vigencia. Inserta código, NIT y dos fechas; el CHECK exige fecha_fin>=fecha_inicio y la FK exige que la empresa exista. Como ejemplo, se crea CNV99 para Textiles el Valle con un rango de fechas válido.»

### 079. `convenios.SQL_ACTUALIZAR` — HU15

**Propósito.** Actualiza la vigencia de un convenio.

**Lectura detallada.** Cambia fecha_inicio y fecha_fin únicamente para el código indicado.

```sql
UPDATE convenio
SET fecha_inicio = %s, fecha_fin = %s
WHERE codigo = %s
```

**Ejemplo.** se extiende la fecha_fin de CNV99 sin cambiar sus descuentos.

**Ejemplo de sustentación.** «Actualiza la vigencia de un convenio. Cambia fecha_inicio y fecha_fin únicamente para el código indicado. Como ejemplo, se extiende la fecha_fin de CNV99 sin cambiar sus descuentos.»

### 080. `convenios.SQL_ELIMINAR` — HU15

**Propósito.** Elimina un convenio si no tiene referencias.

**Lectura detallada.** La FK de paciente_convenio y otras tablas relacionadas impide borrarlo si está en uso.

```sql
DELETE FROM convenio
WHERE codigo = %s
```

**Ejemplo.** CNV01 con pacientes no se elimina; un convenio nuevo sin relaciones sí.

**Ejemplo de sustentación.** «Elimina un convenio si no tiene referencias. La FK de paciente_convenio y otras tablas relacionadas impide borrarlo si está en uso. Como ejemplo, CNV01 con pacientes no se elimina; un convenio nuevo sin relaciones sí.»

### 081. `convenios.SQL_INSERTAR_DESCUENTO` — HU15

**Propósito.** Agrega un porcentaje de descuento a un convenio y tipo.

**Lectura detallada.** Inserta la fila con la llave compuesta convenio+tipo y el CHECK exige porcentaje entre 0 y 100.

```sql
INSERT INTO descuento_convenio (codigo_convenio, codigo_tipo, porcentaje)
VALUES (%s, %s, %s)
```

**Ejemplo.** se agrega a CNV99 un 10% para TC01.

**Ejemplo de sustentación.** «Agrega un porcentaje de descuento a un convenio y tipo. Inserta la fila con la llave compuesta convenio+tipo y el CHECK exige porcentaje entre 0 y 100. Como ejemplo, se agrega a CNV99 un 10% para TC01.»

### 082. `convenios.SQL_ELIMINAR_DESCUENTO` — HU15

**Propósito.** Quita el descuento de un convenio para un tipo.

**Lectura detallada.** El WHERE usa ambas columnas de la llave compuesta para borrar solo ese porcentaje.

```sql
DELETE FROM descuento_convenio
WHERE codigo_convenio = %s AND codigo_tipo = %s
```

**Ejemplo.** se elimina únicamente el descuento de CNV99 y TC01.

**Ejemplo de sustentación.** «Quita el descuento de un convenio para un tipo. El WHERE usa ambas columnas de la llave compuesta para borrar solo ese porcentaje. Como ejemplo, se elimina únicamente el descuento de CNV99 y TC01.»

### 083. `convenios.SQL_INSERTAR_BENEFICIO` — HU15

**Propósito.** Agrega un beneficio textual al convenio.

**Lectura detallada.** Inserta convenio y beneficio; la llave compuesta evita repetir exactamente el mismo texto.

```sql
INSERT INTO convenio_beneficio (codigo_convenio, beneficio)
VALUES (%s, %s)
```

**Ejemplo.** se agrega 'Beneficio de prueba' a CNV01.

**Ejemplo de sustentación.** «Agrega un beneficio textual al convenio. Inserta convenio y beneficio; la llave compuesta evita repetir exactamente el mismo texto. Como ejemplo, se agrega 'Beneficio de prueba' a CNV01.»

### 084. `convenios.SQL_ELIMINAR_BENEFICIO` — HU15

**Propósito.** Elimina un beneficio concreto del convenio.

**Lectura detallada.** Usa convenio y texto del beneficio en el WHERE para no quitar los demás.

```sql
DELETE FROM convenio_beneficio
WHERE codigo_convenio = %s AND beneficio = %s
```

**Ejemplo.** se elimina 'Beneficio de prueba' de CNV01.

**Ejemplo de sustentación.** «Elimina un beneficio concreto del convenio. Usa convenio y texto del beneficio en el WHERE para no quitar los demás. Como ejemplo, se elimina 'Beneficio de prueba' de CNV01.»

### 085. `convenios.SQL_EMPRESAS` — HU15

**Propósito.** Lista empresas para crear convenios.

**Lectura detallada.** Devuelve nit y nombre ordenados alfabéticamente; es la misma lectura de catálogo reutilizada en este módulo.

```sql
SELECT nit, nombre
FROM empresa
ORDER BY nombre
```

**Ejemplo.** el combo permite seleccionar Agroindustrias del Cauca SAS por su NIT.

**Ejemplo de sustentación.** «Lista empresas para crear convenios. Devuelve nit y nombre ordenados alfabéticamente; es la misma lectura de catálogo reutilizada en este módulo. Como ejemplo, el combo permite seleccionar Agroindustrias del Cauca SAS por su NIT.»


---

## 7. Facturación — HU11 a HU13

### 086. `facturacion.SQL_MAX_CONSECUTIVO` — HU11

**Propósito.** Obtiene el último consecutivo de cargos de una consulta.

**Lectura detallada.** MAX(consecutivo) busca el mayor dentro de la consulta y COALESCE devuelve 0 si todavía no hay cargos; Python suma 1.

```sql
SELECT COALESCE(MAX(consecutivo), 0) AS ultimo
FROM cargo
WHERE codigo_consulta = %s
```

**Ejemplo.** si la consulta ya tiene cargos 1 y 2, el siguiente consecutivo es 3.

**Ejemplo de sustentación.** «Obtiene el último consecutivo de cargos de una consulta. MAX(consecutivo) busca el mayor dentro de la consulta y COALESCE devuelve 0 si todavía no hay cargos; Python suma 1. Como ejemplo, si la consulta ya tiene cargos 1 y 2, el siguiente consecutivo es 3.»

### 087. `facturacion.SQL_INSERTAR_CARGO` — HU11

**Propósito.** Inserta un servicio adicional con su precio histórico.

**Lectura detallada.** Guarda consulta, consecutivo, servicio, fecha_hora, cantidad y precio_unitario; el precio se toma del catálogo en ese momento y no se recalcula después.

```sql
INSERT INTO cargo (codigo_consulta, consecutivo, codigo_servicio,
                   fecha_hora, cantidad, precio_unitario)
VALUES (%s, %s, %s, %s, %s, %s)
```

**Ejemplo.** cargar 2 SV01 a una cita EN_CURSO guarda cantidad=2 y precio_unitario=25000.

**Ejemplo de sustentación.** «Inserta un servicio adicional con su precio histórico. Guarda consulta, consecutivo, servicio, fecha_hora, cantidad y precio_unitario; el precio se toma del catálogo en ese momento y no se recalcula después. Como ejemplo, cargar 2 SV01 a una cita EN_CURSO guarda cantidad=2 y precio_unitario=25000.»

### 088. `facturacion.SQL_CARGOS` — HU11/HU12

**Propósito.** Lista los cargos de una consulta con el nombre del servicio.

**Lectura detallada.** Une cargo y servicio y ordena por consecutivo; cantidad*precio_unitario se calcula al mostrar o totalizar, no se almacena.

```sql
SELECT ca.consecutivo, s.nombre AS servicio, ca.cantidad, ca.precio_unitario
FROM cargo ca
JOIN servicio s ON s.codigo = ca.codigo_servicio
WHERE ca.codigo_consulta = %s
ORDER BY ca.consecutivo
```

**Ejemplo.** la consulta 3 devuelve Nebulizacion y Laboratorio clinico en ese orden.

**Ejemplo de sustentación.** «Lista los cargos de una consulta con el nombre del servicio. Une cargo y servicio y ordena por consecutivo; cantidad*precio_unitario se calcula al mostrar o totalizar, no se almacena. Como ejemplo, la consulta 3 devuelve Nebulizacion y Laboratorio clinico en ese orden.»

### 089. `facturacion.SQL_DETALLE` — HU12

**Propósito.** Devuelve la cita, el valor con descuento y el total de la factura.

**Lectura detallada.** ROUND calcula valor_consulta=costo_aplicado*(1-descuento_aplicado/100) con dos decimales; la subconsulta SUM agrega cantidad*precio_unitario de cargos y COALESCE usa 0 si no hay.

```sql
SELECT c.codigo_consulta, c.fecha, c.hora, c.estado, c.numero_turno, c.hora_llegada,
       c.descuento_aplicado, c.costo_aplicado, c.id_paciente, c.id_medico, c.codigo_tipo,
       ROUND(c.costo_aplicado * (1 - c.descuento_aplicado / 100), 2) AS valor_consulta,
       ROUND(c.costo_aplicado * (1 - c.descuento_aplicado / 100), 2)
         + COALESCE((SELECT SUM(ca.cantidad * ca.precio_unitario)
                     FROM cargo ca
                     WHERE ca.codigo_consulta = c.codigo_consulta), 0) AS total
FROM consulta c
WHERE c.codigo_consulta = %s
```

**Ejemplo.** la cita 1 devuelve valor_consulta=45000.00, un cargo de 25000 y total=70000.00.

**Ejemplo de sustentación.** «No guardo el total: lo calculo. Primero aplico el descuento histórico a costo_aplicado y después sumo los subtotales de los cargos. En la cita 1, 45000 de consulta más 25000 de laboratorio dan 70000; cambiar la tarifa actual no cambia este histórico.»

### 090. `facturacion.SQL_TIENE_FACTURA` — HU11/HU12

**Propósito.** Verifica si una consulta ya tiene factura.

**Lectura detallada.** Busca factura por codigo_consulta; si devuelve una fila, Python rechaza agregar cargos o volver a facturar.

```sql
SELECT numero
FROM factura
WHERE codigo_consulta = %s
```

**Ejemplo.** para la consulta 1 devuelve la factura 1 y bloquea nuevos cargos.

**Ejemplo de sustentación.** «Verifica si una consulta ya tiene factura. Busca factura por codigo_consulta; si devuelve una fila, Python rechaza agregar cargos o volver a facturar. Como ejemplo, para la consulta 1 devuelve la factura 1 y bloquea nuevos cargos.»

### 091. `facturacion.SQL_INSERTAR_FACTURA` — HU12

**Propósito.** Crea una factura y devuelve su número.

**Lectura detallada.** Inserta consulta y fecha; la UNIQUE permite solo una factura por consulta y RETURNING entrega el número generado por IDENTITY.

```sql
INSERT INTO factura (codigo_consulta, fecha)
VALUES (%s, %s)
RETURNING numero
```

**Ejemplo.** al facturar una cita EN_CURSO se obtiene el nuevo numero sin hacer otro SELECT.

**Ejemplo de sustentación.** «Crea una factura y devuelve su número. Inserta consulta y fecha; la UNIQUE permite solo una factura por consulta y RETURNING entrega el número generado por IDENTITY. Como ejemplo, al facturar una cita EN_CURSO se obtiene el nuevo numero sin hacer otro SELECT.»

### 092. `facturacion.SQL_FINALIZAR` — HU12

**Propósito.** Marca la consulta como FINALIZADA al facturarla.

**Lectura detallada.** Actualiza únicamente el estado por codigo_consulta dentro de la misma transacción de la factura.

```sql
UPDATE consulta
SET estado = 'FINALIZADA'
WHERE codigo_consulta = %s
```

**Ejemplo.** después de generar la factura, la cita deja de aparecer entre las EN_CURSO.

**Ejemplo de sustentación.** «Marca la consulta como FINALIZADA al facturarla. Actualiza únicamente el estado por codigo_consulta dentro de la misma transacción de la factura. Como ejemplo, después de generar la factura, la cita deja de aparecer entre las EN_CURSO.»

### 093. `facturacion.SQL_INSERTAR_DEUDA` — HU13

**Propósito.** Inserta una deuda PENDIENTE solo cuando queda una diferencia positiva.

**Lectura detallada.** INSERT...SELECT toma el número de la factura recién creada; fecha y valor son parámetros y la condición %s>0 evita insertar si pagó completo.

```sql
INSERT INTO deuda (numero_factura, fecha_registro, valor, estado)
SELECT f.numero, %s, %s, 'PENDIENTE'
FROM factura f
WHERE f.codigo_consulta = %s AND %s > 0
```

**Ejemplo.** si el total es 70000 y pagó 50000, inserta una deuda de 20000; si pagó 70000 no inserta fila.

**Ejemplo de sustentación.** «Inserta una deuda PENDIENTE solo cuando queda una diferencia positiva. INSERT...SELECT toma el número de la factura recién creada; fecha y valor son parámetros y la condición %s>0 evita insertar si pagó completo. Como ejemplo, si el total es 70000 y pagó 50000, inserta una deuda de 20000; si pagó 70000 no inserta fila.»

### 094. `facturacion.SQL_DEUDAS_PENDIENTES` — HU13

**Propósito.** Lista deudas pendientes con paciente y factura, con filtro opcional.

**Lectura detallada.** Une deuda→factura→consulta→paciente para obtener id y nombre; el patrón (texto vacío OR LIKE) permite filtrar por identificación.

```sql
SELECT d.numero_factura, d.fecha_registro, d.valor, f.fecha AS fecha_factura,
       c.id_paciente, p.nombres || ' ' || p.apellidos AS paciente
FROM deuda d
JOIN factura f ON f.numero = d.numero_factura
JOIN consulta c ON c.codigo_consulta = f.codigo_consulta
JOIN paciente p ON p.identificacion = c.id_paciente
WHERE d.estado = 'PENDIENTE' AND (%s = '' OR c.id_paciente LIKE %s)
ORDER BY d.fecha_registro
```

**Ejemplo.** texto='105' devuelve solo pendientes cuyo id_paciente contiene 105; texto='' devuelve todas.

**Ejemplo de sustentación.** «Lista deudas pendientes con paciente y factura, con filtro opcional. Une deuda→factura→consulta→paciente para obtener id y nombre; el patrón (texto vacío OR LIKE) permite filtrar por identificación. Como ejemplo, texto='105' devuelve solo pendientes cuyo id_paciente contiene 105; texto='' devuelve todas.»

### 095. `facturacion.SQL_DEUDAS_PACIENTE` — HU13

**Propósito.** Lista todas las deudas de un paciente, pendientes y pagadas.

**Lectura detallada.** Sigue deuda→factura→consulta para llegar al paciente y ordena por fecha_registro sin filtrar el estado.

```sql
SELECT d.numero_factura, d.fecha_registro, d.valor, d.estado
FROM deuda d
JOIN factura f ON f.numero = d.numero_factura
JOIN consulta c ON c.codigo_consulta = f.codigo_consulta
WHERE c.id_paciente = %s
ORDER BY d.fecha_registro
```

**Ejemplo.** para el paciente de la factura 4 devuelve también su deuda PAGADA.

**Ejemplo de sustentación.** «Lista todas las deudas de un paciente, pendientes y pagadas. Sigue deuda→factura→consulta para llegar al paciente y ordena por fecha_registro sin filtrar el estado. Como ejemplo, para el paciente de la factura 4 devuelve también su deuda PAGADA.»

### 096. `facturacion.SQL_MARCAR_PAGADA` — HU13

**Propósito.** Marca una deuda como PAGADA.

**Lectura detallada.** Actualiza por numero_factura y exige estado=PENDIENTE, evitando cambiar de nuevo una deuda ya pagada.

```sql
UPDATE deuda
SET estado = 'PAGADA'
WHERE numero_factura = %s AND estado = 'PENDIENTE'
```

**Ejemplo.** pagar la deuda de la factura 3 cambia su estado y desaparece del listado de pendientes.

**Ejemplo de sustentación.** «Marca una deuda como PAGADA. Actualiza por numero_factura y exige estado=PENDIENTE, evitando cambiar de nuevo una deuda ya pagada. Como ejemplo, pagar la deuda de la factura 3 cambia su estado y desaparece del listado de pendientes.»


---

## 8. Reportes del director — HU18 a HU22

### 097. `reportes.SQL_SERVICIOS` — HU18

**Propósito.** Lista servicios con costo para el director.

**Lectura detallada.** Lee código, nombre y costo, ordenados por nombre; coincide con el listado del catálogo pero pertenece al reporte HU18.

```sql
SELECT codigo, nombre, costo
FROM servicio
ORDER BY nombre
```

**Ejemplo.** devuelve los ocho servicios de prueba con sus precios.

**Ejemplo de sustentación.** «Lista servicios con costo para el director. Lee código, nombre y costo, ordenados por nombre; coincide con el listado del catálogo pero pertenece al reporte HU18. Como ejemplo, devuelve los ocho servicios de prueba con sus precios.»

### 098. `reportes.SQL_ESPECIALIDADES_MEDICOS` — HU18

**Propósito.** Devuelve una fila por médico dentro de cada especialidad.

**Lectura detallada.** Une especialidad→medico_especialidad→medico y ordena por especialidad y apellido; Python agrupa las filas sin usar string_agg.

```sql
SELECT e.codigo, e.nombre AS especialidad,
       m.identificacion, m.nombres, m.apellidos
FROM especialidad e
JOIN medico_especialidad me ON me.codigo_especialidad = e.codigo
JOIN medico m ON m.identificacion = me.id_medico
ORDER BY e.nombre, m.apellidos
```

**Ejemplo.** Medicina General produce una fila para M001, otra para M005 y otra para M008.

**Ejemplo de sustentación.** «Devuelve una fila por médico dentro de cada especialidad. Une especialidad→medico_especialidad→medico y ordena por especialidad y apellido; Python agrupa las filas sin usar string_agg. Como ejemplo, Medicina General produce una fila para M001, otra para M005 y otra para M008.»

### 099. `reportes.SQL_INGRESOS_MES` — HU20

**Propósito.** Calcula unidades y subtotal de cada servicio facturado en un mes y año.

**Lectura detallada.** Une cargo con factura y servicio, filtra con EXTRACT(MONTH/YEAR) sobre factura.fecha y GROUP BY suma cantidades y cantidad*precio_unitario.

```sql
SELECT s.codigo, s.nombre,
       SUM(ca.cantidad) AS unidades,
       SUM(ca.cantidad * ca.precio_unitario) AS subtotal
FROM cargo ca
JOIN factura f ON f.codigo_consulta = ca.codigo_consulta
JOIN servicio s ON s.codigo = ca.codigo_servicio
WHERE EXTRACT(MONTH FROM f.fecha) = %s AND EXTRACT(YEAR FROM f.fecha) = %s
GROUP BY s.codigo, s.nombre
ORDER BY subtotal DESC
```

**Ejemplo.** en el mes actual agrupa los cargos facturados y ordena de mayor a menor subtotal.

**Ejemplo de sustentación.** «Calcula unidades y subtotal de cada servicio facturado en un mes y año. Une cargo con factura y servicio, filtra con EXTRACT(MONTH/YEAR) sobre factura.fecha y GROUP BY suma cantidades y cantidad*precio_unitario. Como ejemplo, en el mes actual agrupa los cargos facturados y ordena de mayor a menor subtotal.»

### 100. `reportes.SQL_INGRESOS_TOTAL` — HU20

**Propósito.** Calcula el total mensual de servicios adicionales.

**Lectura detallada.** Usa el mismo JOIN y filtro del detalle pero sin GROUP BY, de modo que SUM entrega una sola cifra; COALESCE devuelve 0 si no hay ingresos.

```sql
SELECT COALESCE(SUM(ca.cantidad * ca.precio_unitario), 0) AS total
FROM cargo ca
JOIN factura f ON f.codigo_consulta = ca.codigo_consulta
WHERE EXTRACT(MONTH FROM f.fecha) = %s AND EXTRACT(YEAR FROM f.fecha) = %s
```

**Ejemplo.** si solo hay un cargo de 40000 en el mes, devuelve total=40000.00.

**Ejemplo de sustentación.** «Calcula el total mensual de servicios adicionales. Usa el mismo JOIN y filtro del detalle pero sin GROUP BY, de modo que SUM entrega una sola cifra; COALESCE devuelve 0 si no hay ingresos. Como ejemplo, si solo hay un cargo de 40000 en el mes, devuelve total=40000.00.»

### 101. `reportes.SQL_MINUTOS_ATENDIDOS` — HU21

**Propósito.** Suma minutos atendidos por médico dentro del periodo.

**Lectura detallada.** Une consulta con tipo_consulta para obtener duracion_minutos, filtra EN_CURSO/FINALIZADA y el rango de fechas, y agrupa por médico.

```sql
SELECT c.id_medico, SUM(t.duracion_minutos) AS minutos
FROM consulta c
JOIN tipo_consulta t ON t.codigo = c.codigo_tipo
WHERE (c.estado = 'EN_CURSO' OR c.estado = 'FINALIZADA')
  AND c.fecha >= %s AND c.fecha <= %s
GROUP BY c.id_medico
```

**Ejemplo.** si un médico finalizó una general de 30 y una especializada de 45, suma 75 minutos.

**Ejemplo de sustentación.** «Suma minutos atendidos por médico dentro del periodo. Une consulta con tipo_consulta para obtener duracion_minutos, filtra EN_CURSO/FINALIZADA y el rango de fechas, y agrupa por médico. Como ejemplo, si un médico finalizó una general de 30 y una especializada de 45, suma 75 minutos.»

### 102. `reportes.SQL_FRANJAS_MEDICOS` — HU21

**Propósito.** Obtiene las franjas de los médicos, opcionalmente de una especialidad.

**Lectura detallada.** Une medico con horario; el EXISTS filtra por especialidad sin multiplicar las franjas de quien tiene varias. Python calcula las veces que cada día ocurre en el periodo.

```sql
SELECT m.identificacion, m.nombres, m.apellidos,
       h.dia, h.hora_inicio, h.hora_fin
FROM medico m
JOIN horario h ON h.id_medico = m.identificacion
WHERE (%s = '' OR EXISTS (
          SELECT 1 FROM medico_especialidad me
          WHERE me.id_medico = m.identificacion AND me.codigo_especialidad = %s))
```

**Ejemplo.** con ESP01 devuelve franjas de M001, M005 y M008, sin duplicar a M001 por su otra especialidad.

**Ejemplo de sustentación.** «Obtiene las franjas de los médicos, opcionalmente de una especialidad. Une medico con horario; el EXISTS filtra por especialidad sin multiplicar las franjas de quien tiene varias. Python calcula las veces que cada día ocurre en el periodo. Como ejemplo, con ESP01 devuelve franjas de M001, M005 y M008, sin duplicar a M001 por su otra especialidad.»

### 103. `reportes.SQL_TOP_SERVICIOS` — HU22

**Propósito.** Obtiene los diez servicios más solicitados por unidades.

**Lectura detallada.** Une cargo, consulta y servicio, aplica filtros opcionales de fecha, agrupa por servicio, suma cantidades y ordena descendente con FETCH FIRST 10.

```sql
SELECT s.codigo, s.nombre, SUM(ca.cantidad) AS unidades
FROM cargo ca
JOIN consulta c ON c.codigo_consulta = ca.codigo_consulta
JOIN servicio s ON s.codigo = ca.codigo_servicio
WHERE (%s = '' OR c.fecha >= %s) AND (%s = '' OR c.fecha <= %s)
GROUP BY s.codigo, s.nombre
ORDER BY unidades DESC
FETCH FIRST 10 ROWS ONLY
```

**Ejemplo.** si se cargaron 4 laboratorios y 2 curaciones, Laboratorio clinico queda por encima de Curacion.

**Ejemplo de sustentación.** «Obtiene los diez servicios más solicitados por unidades. Une cargo, consulta y servicio, aplica filtros opcionales de fecha, agrupa por servicio, suma cantidades y ordena descendente con FETCH FIRST 10. Como ejemplo, si se cargaron 4 laboratorios y 2 curaciones, Laboratorio clinico queda por encima de Curacion.»

### 104. `reportes.SQL_TASA` — HU22

**Propósito.** Cuenta en una sola consulta el total de citas y las canceladas del periodo.

**Lectura detallada.** COUNT(*) da el denominador y SUM(CASE WHEN estado=CANCELADA...) da el numerador; Python calcula canceladas*100/total y redondea a un decimal.

```sql
SELECT COUNT(*) AS total,
       COALESCE(SUM(CASE WHEN estado = 'CANCELADA' THEN 1 ELSE 0 END), 0) AS canceladas
FROM consulta
WHERE (%s = '' OR fecha >= %s) AND (%s = '' OR fecha <= %s)
```

**Ejemplo.** 11 canceladas entre 32 citas producen una tasa de 34.4%.

**Ejemplo de sustentación.** «Cuenta en una sola consulta el total de citas y las canceladas del periodo. COUNT(*) da el denominador y SUM(CASE WHEN estado=CANCELADA...) da el numerador; Python calcula canceladas*100/total y redondea a un decimal. Como ejemplo, 11 canceladas entre 32 citas producen una tasa de 34.4%.»


---

## Apéndice A. Consultas auxiliares de pruebas

Estas sentencias no pertenecen al flujo de las HU, pero también existen en el repositorio. `probar_todo.py` crea y elimina registros `TEST...` para no alterar la demostración; `volcar.py` solo lee identificadores para comparar salidas.

### A01. `probar_todo.SQL_LIMPIEZA[1]`

**Propósito.** Elimina deudas de facturas del paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM deuda WHERE numero_factura IN (SELECT f.numero FROM factura f JOIN consulta c ON c.codigo_consulta = f.codigo_consulta WHERE c.id_paciente = 'TESTPAC01')
```

**Ejemplo de sustentación.** «Elimina deudas de facturas del paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 1 forma parte de la limpieza ordenada de hijos a padres.»

### A02. `probar_todo.SQL_LIMPIEZA[2]`

**Propósito.** Elimina facturas del paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM factura WHERE codigo_consulta IN (SELECT codigo_consulta FROM consulta WHERE id_paciente = 'TESTPAC01')
```

**Ejemplo de sustentación.** «Elimina facturas del paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 2 forma parte de la limpieza ordenada de hijos a padres.»

### A03. `probar_todo.SQL_LIMPIEZA[3]`

**Propósito.** Elimina cargos del paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM cargo WHERE codigo_consulta IN (SELECT codigo_consulta FROM consulta WHERE id_paciente = 'TESTPAC01')
```

**Ejemplo de sustentación.** «Elimina cargos del paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 3 forma parte de la limpieza ordenada de hijos a padres.»

### A04. `probar_todo.SQL_LIMPIEZA[4]`

**Propósito.** Elimina consultas del paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM consulta WHERE id_paciente = 'TESTPAC01'
```

**Ejemplo de sustentación.** «Elimina consultas del paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 4 forma parte de la limpieza ordenada de hijos a padres.»

### A05. `probar_todo.SQL_LIMPIEZA[5]`

**Propósito.** Elimina teléfonos del primer paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM paciente_telefono WHERE id_paciente = 'TESTPAC01'
```

**Ejemplo de sustentación.** «Elimina teléfonos del primer paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 5 forma parte de la limpieza ordenada de hijos a padres.»

### A06. `probar_todo.SQL_LIMPIEZA[6]`

**Propósito.** Elimina afiliaciones de los dos pacientes de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM afiliado WHERE id_paciente IN ('TESTPAC01', 'TESTPAC02')
```

**Ejemplo de sustentación.** «Elimina afiliaciones de los dos pacientes de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 6 forma parte de la limpieza ordenada de hijos a padres.»

### A07. `probar_todo.SQL_LIMPIEZA[7]`

**Propósito.** Elimina teléfonos del segundo paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM paciente_telefono WHERE id_paciente = 'TESTPAC02'
```

**Ejemplo de sustentación.** «Elimina teléfonos del segundo paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 7 forma parte de la limpieza ordenada de hijos a padres.»

### A08. `probar_todo.SQL_LIMPIEZA[8]`

**Propósito.** Elimina el segundo paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM paciente WHERE identificacion = 'TESTPAC02'
```

**Ejemplo de sustentación.** «Elimina el segundo paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 8 forma parte de la limpieza ordenada de hijos a padres.»

### A09. `probar_todo.SQL_LIMPIEZA[9]`

**Propósito.** Elimina el primer paciente de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM paciente WHERE identificacion = 'TESTPAC01'
```

**Ejemplo de sustentación.** «Elimina el primer paciente de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 9 forma parte de la limpieza ordenada de hijos a padres.»

### A10. `probar_todo.SQL_LIMPIEZA[10]`

**Propósito.** Elimina franjas del médico de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM horario WHERE id_medico = 'TESTMED01'
```

**Ejemplo de sustentación.** «Elimina franjas del médico de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 10 forma parte de la limpieza ordenada de hijos a padres.»

### A11. `probar_todo.SQL_LIMPIEZA[11]`

**Propósito.** Elimina teléfonos del médico de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM medico_telefono WHERE id_medico = 'TESTMED01'
```

**Ejemplo de sustentación.** «Elimina teléfonos del médico de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 11 forma parte de la limpieza ordenada de hijos a padres.»

### A12. `probar_todo.SQL_LIMPIEZA[12]`

**Propósito.** Elimina especialidades del médico de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM medico_especialidad WHERE id_medico = 'TESTMED01'
```

**Ejemplo de sustentación.** «Elimina especialidades del médico de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 12 forma parte de la limpieza ordenada de hijos a padres.»

### A13. `probar_todo.SQL_LIMPIEZA[13]`

**Propósito.** Elimina el médico de prueba.

**Lectura detallada.** Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas.

```sql
DELETE FROM medico WHERE identificacion = 'TESTMED01'
```

**Ejemplo de sustentación.** «Elimina el médico de prueba. Se ejecuta antes y después de las pruebas para dejar la base sin los registros TEST; las subconsultas localizan primero las filas relacionadas. Como ejemplo, la sentencia 13 forma parte de la limpieza ordenada de hijos a padres.»

### A14. `probar_todo.preparar — franja de prueba`

**Propósito.** Crea una franja de prueba para el médico TESTMED01.

**Lectura detallada.** Se repite para los días 1 a 7 con 00:00-23:59, así las pruebas no dependen de la hora real de ejecución.

```sql
INSERT INTO horario (id_medico, consecutivo, dia, hora_inicio, hora_fin) VALUES (%s, %s, %s, %s, %s)
```

**Ejemplo de sustentación.** «Crea una franja de prueba para el médico TESTMED01. Se repite para los días 1 a 7 con 00:00-23:59, así las pruebas no dependen de la hora real de ejecución. Como ejemplo, ('TESTMED01', 1, 1, '00:00', '23:59') crea la franja del lunes.»

### A15. `pruebas_unitarias/volcar.py — ids de médicos`

**Propósito.** Obtiene ordenadamente los identificadores de médicos para probar validaciones.

**Lectura detallada.** ORDER BY 1 ordena por la primera (y única) columna y hace determinista la lista usada por el comparador.

```sql
SELECT identificacion FROM medico ORDER BY 1
```

**Ejemplo de sustentación.** «Obtiene ordenadamente los identificadores de médicos para probar validaciones. ORDER BY 1 ordena por la primera (y única) columna y hace determinista la lista usada por el comparador. Como ejemplo, devuelve M001, M002, … para recorrerlos en las pruebas.»

### A16. `pruebas_unitarias/volcar.py — ids de pacientes`

**Propósito.** Obtiene los identificadores de pacientes para las comparaciones.

**Lectura detallada.** Ordena por identificación para que las dos versiones del código recorran exactamente los mismos casos.

```sql
SELECT identificacion FROM paciente ORDER BY 1
```

**Ejemplo de sustentación.** «Obtiene los identificadores de pacientes para las comparaciones. Ordena por identificación para que las dos versiones del código recorran exactamente los mismos casos. Como ejemplo, permite probar detalle e historial de cada paciente en igual orden.»

### A17. `pruebas_unitarias/volcar.py — códigos de tipos`

**Propósito.** Obtiene los códigos de tipos de consulta para probar costos.

**Lectura detallada.** Ordena por código y asegura que la comparación use los mismos tipos en cada ejecución.

```sql
SELECT codigo FROM tipo_consulta ORDER BY 1
```

**Ejemplo de sustentación.** «Obtiene los códigos de tipos de consulta para probar costos. Ordena por código y asegura que la comparación use los mismos tipos en cada ejecución. Como ejemplo, devuelve TC01, TC02, TC03 y TC04.»


---

## Apéndice B. Recordatorio para preguntas del evaluador

- **¿Por qué no concatenan valores?** Porque `%s` permite que psycopg envíe los datos por separado; evita errores de comillas e inyección SQL.
- **¿Por qué hay filtros con un parámetro vacío seguido de OR?** Porque la misma consulta sirve con y sin filtro sin armar SQL dinámico.
- **¿Por qué `COALESCE(MAX(...),0)`?** Porque `MAX` de un conjunto vacío es NULL y el siguiente consecutivo debe ser 1.
- **¿Por qué `RETURNING`?** Porque devuelve el ID generado en la misma escritura y evita otra consulta.
- **¿Qué significa cruce de intervalos?** Dos rangos se cruzan cuando `inicio_1 < fin_2` y `inicio_2 < fin_1`.
- **¿Qué queda fuera de SQL?** Agrupar nombres para una plantilla, contar días de la semana del calendario y redondear para presentación; no afecta las reglas de negocio ni los resultados.
- **¿Cómo se comprobó el comportamiento?** La base vacía carga con `01_ddl.sql` y `02_datos.sql`; `probar_todo.py` termina con 30/30 pruebas y `pruebas_unitarias/comparar.py` reporta equivalencia y determinismo sin diferencias.
