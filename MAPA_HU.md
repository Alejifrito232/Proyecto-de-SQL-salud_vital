# Mapa HU → pantalla → función → consulta SQL

Relaciona cada historia de usuario del informe (HU01–HU22) con la ruta Flask
(`app/app.py`), la función que la resuelve (`app/consultas/*.py`) y las
constantes `SQL_*` que ejecuta. Todas las consultas son parametrizadas (`%s`).

## Recepcionista (usuario `recepcion`)

| HU | Ruta | Función | Consultas SQL |
|----|------|---------|---------------|
| HU01 Iniciar sesión | `/login`, `/menu` | `auth.validar_login`, `auth.rol_requerido` | — (sin tabla de usuarios, ver informe §4) |
| HU02 Registrar/actualizar/eliminar pacientes | `/pacientes`, `/pacientes/nuevo`, `/pacientes/<id>/editar`, `/pacientes/<id>/eliminar` | `pacientes.listar_pacientes`, `detalle`, `guardar`, `eliminar` | `pacientes.SQL_LISTAR`, `SQL_OBTENER`, `SQL_INSERTAR`, `SQL_ACTUALIZAR`, `SQL_INSERTAR_AFILIADO`, `SQL_INSERTAR_CONVENIO`, `SQL_INSERTAR_TELEFONO`, `SQL_BORRAR_*`, `SQL_ELIMINAR` |
| HU03 Médicos disponibles por especialidad | `/disponibilidad` | `disponibilidad.medicos_disponibles` | `disponibilidad.SQL_MEDICOS`, `SQL_FRANJAS_DIA`, `SQL_CITAS_DIA` |
| HU04 Costo por tipo de consulta | `/costos` | `catalogos.costos_tipos` | `catalogos.SQL_COSTOS` |
| HU05 Descuentos de convenios | `/convenios` | `convenios.buscar`, `convenios.detalle` | `convenios.SQL_BUSCAR`, `SQL_DETALLE`, `SQL_DESCUENTOS`, `SQL_BENEFICIOS` |
| HU06 Costo total (identificación + tipo) | `/costo-total` | `convenios.calcular_costo_total` | `convenios.SQL_DESCUENTO_VIGENTE`, `catalogos.SQL_TIPO_POR_CODIGO` |
| HU07 Agendar cita | `/agendar` | `citas.agendar`, `citas.validar_fecha_hora` | `citas.SQL_FRANJAS_MEDICO`, `SQL_CITAS_MEDICO_DIA`, `SQL_INSERCION` |
| HU08 Cancelar cita | `/citas-programadas`, `/cancelar/<codigo>` | `citas.citas_programadas`, `citas.cancelar` | `citas.SQL_PROGRAMADAS`, `SQL_CANCELAR` |
| HU09 Registrar llegada | `/llegada` | `citas.citas_pendientes_de_hoy`, `citas.registrar_llegada` | `citas.SQL_CITAS_PACIENTE_HOY`, `SQL_LLEGADA` |
| HU10 Turno sin cita | `/turno` | `citas.asignar_turno` | `citas.SQL_MAX_TURNO`, `SQL_INSERCION` |
| HU11 Cargar servicios adicionales | `/cargos`, `/cargos/<codigo>` | `facturacion.agregar_cargo` | `facturacion.SQL_TIENE_FACTURA`, `SQL_MAX_CONSECUTIVO`, `SQL_INSERTAR_CARGO` |
| HU12 Generar factura | `/facturar`, `/facturar/<codigo>` | `facturacion.detalle`, `facturacion.facturar` | `facturacion.SQL_CARGOS`, `SQL_INSERTAR_FACTURA`, `SQL_FINALIZAR` |
| HU13 Registrar deuda | `/facturar/<codigo>`, `/deudas` | `facturacion.facturar`, `deudas_pendientes`, `marcar_pagada` | `facturacion.SQL_INSERTAR_DEUDA`, `SQL_DEUDAS_PENDIENTES`, `SQL_MARCAR_PAGADA` |

## Administrador (usuario `admin`)

| HU | Ruta | Función | Consultas SQL |
|----|------|---------|---------------|
| HU14 Modificar costos por tipo | `/admin/tarifas` | `catalogos.actualizar('tipo_consulta', ...)` | `catalogos.SQL_ACTUALIZAR_TIPO` |
| HU15 Descuentos y beneficios de convenios | `/admin/convenios` y subrutas | `convenios.crear_convenio`, `actualizar_fechas`, `eliminar_convenio`, `agregar_descuento`, `quitar_descuento`, `agregar_beneficio`, `quitar_beneficio` | `convenios.SQL_INSERTAR`, `SQL_ACTUALIZAR`, `SQL_ELIMINAR`, `SQL_INSERTAR_DESCUENTO`, `SQL_ELIMINAR_DESCUENTO`, `SQL_INSERTAR_BENEFICIO`, `SQL_ELIMINAR_BENEFICIO` |
| HU16 Médicos y horarios | `/admin/medicos` y subrutas | `medicos.guardar`, `eliminar`, `agregar_franja`, `eliminar_franja` | `medicos.SQL_INSERTAR`, `SQL_ACTUALIZAR`, `SQL_INSERTAR_ESPECIALIDAD`, `SQL_INSERTAR_TELEFONO`, `SQL_INSERTAR_FRANJA`, `SQL_ELIMINAR_FRANJA`, `SQL_ELIMINAR` |
| HU17 Catálogos | `/admin/catalogos` y subrutas | `catalogos.listar`, `crear`, `actualizar`, `eliminar` | `catalogos.SQL_INSERTAR_*`, `SQL_ACTUALIZAR_*`, `SQL_ELIMINAR_*`, `SQL_LISTAR_*` |

## Director (usuario `director`)

| HU | Ruta | Función | Consultas SQL | Filtros |
|----|------|---------|---------------|---------|
| HU18 Servicios y especialidades | `/director/servicios` | `reportes.servicios_y_especialidades` | `reportes.SQL_SERVICIOS`, `SQL_ESPECIALIDADES_MEDICOS` | — |
| HU19 Citas de un paciente | `/director/citas-paciente` | `citas.citas_de_paciente` | `citas.SQL_CITAS_DE_PACIENTE` | identificación, fechas, estado |
| HU20 Ingresos mensuales por servicios | `/director/ingresos` | `reportes.ingresos_del_mes` | `reportes.SQL_INGRESOS_MES` | mes, año |
| HU21 Ocupación de médicos | `/director/ocupacion` | `reportes.ocupacion` | `reportes.SQL_MINUTOS_ATENDIDOS`, `SQL_FRANJAS_MEDICOS` | periodo, especialidad |
| HU22 Servicios más solicitados y cancelación | `/director/servicios-top` | `reportes.top_servicios`, `reportes.tasa_cancelacion` | `reportes.SQL_TOP_SERVICIOS`, `SQL_CANCELADAS`, `SQL_TOTAL_CITAS` | periodo |

## Reglas que valida la aplicación (informe §4.4)

- Cruces de citas del médico: `citas.validar_fecha_hora` (HU07, HU10).
- Cruces de franjas horarias: `medicos.agregar_franja` (HU16).
- Médico con al menos una especialidad: `medicos.guardar` (HU16).
- Coherencia entre `categoria` y subtipo: `pacientes.validar` (HU02).
- No agregar cargos a una consulta facturada: `facturacion.agregar_cargo` (HU11).
