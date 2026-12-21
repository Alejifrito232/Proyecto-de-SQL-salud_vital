# Catálogos (HU04 y HU17): tipos de consulta, aseguradoras, especialidades,
# servicios y empresas. Solo consultas sencillas con psycopg2.
from db import consultar, transaccion


# --- Tipos de consulta ---

# HU04 (costos_tipos) - Muestra el costo vigente de cada tipo de consulta.
SQL_COSTOS = """
    SELECT codigo, nombre, costo, duracion_minutos
    FROM tipo_consulta
    ORDER BY nombre
"""

# HU04/HU07 (obtener_tipo) - Datos de un tipo de consulta por su código.
SQL_TIPO_POR_CODIGO = """
    SELECT codigo, nombre, costo, duracion_minutos
    FROM tipo_consulta
    WHERE codigo = %s
"""

# HU14/HU17 (actualizar_tipo / crear_tipo) - El administrador cambia la tarifa.
SQL_ACTUALIZAR_TIPO = """
    UPDATE tipo_consulta
    SET nombre = %s, costo = %s, duracion_minutos = %s
    WHERE codigo = %s
"""

# HU17 (crear_tipo) - Registra un tipo de consulta nuevo.
SQL_INSERTAR_TIPO = """
    INSERT INTO tipo_consulta (codigo, nombre, costo, duracion_minutos)
    VALUES (%s, %s, %s, %s)
"""

# HU17 (eliminar_tipo) - Borra un tipo de consulta (falla si está en uso).
SQL_ELIMINAR_TIPO = """
    DELETE FROM tipo_consulta
    WHERE codigo = %s
"""

# --- Aseguradoras ---

# HU02/HU17 (listar_aseguradoras) - Listado simple del catálogo.
SQL_LISTAR_ASEGURADORAS = """
    SELECT codigo, nombre
    FROM aseguradora
    ORDER BY nombre
"""

# HU17 (crear_aseguradora) - Nueva aseguradora.
SQL_INSERTAR_ASEGURADORA = """
    INSERT INTO aseguradora (codigo, nombre)
    VALUES (%s, %s)
"""

# HU17 (actualizar_aseguradora) - Cambia el nombre de la aseguradora.
SQL_ACTUALIZAR_ASEGURADORA = """
    UPDATE aseguradora
    SET nombre = %s
    WHERE codigo = %s
"""

# HU17 (eliminar_aseguradora) - Borra una aseguradora (falla si está en uso).
SQL_ELIMINAR_ASEGURADORA = """
    DELETE FROM aseguradora
    WHERE codigo = %s
"""

# --- Especialidades ---

# HU16/HU17 (listar_especialidades) - Listado simple del catálogo.
SQL_LISTAR_ESPECIALIDADES = """
    SELECT codigo, nombre
    FROM especialidad
    ORDER BY nombre
"""

# HU17 (crear_especialidad) - Nueva especialidad.
SQL_INSERTAR_ESPECIALIDAD = """
    INSERT INTO especialidad (codigo, nombre)
    VALUES (%s, %s)
"""

# HU17 (actualizar_especialidad) - Cambia el nombre de la especialidad.
SQL_ACTUALIZAR_ESPECIALIDAD = """
    UPDATE especialidad
    SET nombre = %s
    WHERE codigo = %s
"""

# HU17 (eliminar_especialidad) - Borra una especialidad (falla si está en uso).
SQL_ELIMINAR_ESPECIALIDAD = """
    DELETE FROM especialidad
    WHERE codigo = %s
"""

# --- Servicios ---

# HU11/HU17 (listar_servicios) - Listado simple del catálogo.
SQL_LISTAR_SERVICIOS = """
    SELECT codigo, nombre, costo
    FROM servicio
    ORDER BY nombre
"""

# HU11 (obtener_servicio) - Costo actual de un servicio (se guarda histórico en el cargo).
SQL_SERVICIO_POR_CODIGO = """
    SELECT codigo, nombre, costo
    FROM servicio
    WHERE codigo = %s
"""

# HU17 (crear_servicio) - Nuevo servicio con su costo.
SQL_INSERTAR_SERVICIO = """
    INSERT INTO servicio (codigo, nombre, costo)
    VALUES (%s, %s, %s)
"""

# HU17 (actualizar_servicio) - Cambia nombre o costo del servicio.
SQL_ACTUALIZAR_SERVICIO = """
    UPDATE servicio
    SET nombre = %s, costo = %s
    WHERE codigo = %s
"""

# HU17 (eliminar_servicio) - Borra un servicio (falla si está en uso).
SQL_ELIMINAR_SERVICIO = """
    DELETE FROM servicio
    WHERE codigo = %s
"""

# --- Empresas (clientes de convenios) ---

# HU17 (listar_empresas) - Listado simple del catálogo.
SQL_LISTAR_EMPRESAS = """
    SELECT nit, nombre
    FROM empresa
    ORDER BY nombre
"""

# HU17 (detallar_empresa) - Teléfonos registrados de una empresa.
SQL_TELEFONOS_EMPRESA = """
    SELECT telefono
    FROM empresa_telefono
    WHERE nit = %s
    ORDER BY telefono
"""

# HU17 (crear_empresa) - Nueva empresa.
SQL_INSERTAR_EMPRESA = """
    INSERT INTO empresa (nit, nombre)
    VALUES (%s, %s)
"""

# HU17 (actualizar_empresa) - Cambia el nombre de la empresa.
SQL_ACTUALIZAR_EMPRESA = """
    UPDATE empresa
    SET nombre = %s
    WHERE nit = %s
"""

# HU17 (crear_empresa) - Teléfono adicional de la empresa (mismo transaction).
SQL_INSERTAR_TELEFONO_EMPRESA = """
    INSERT INTO empresa_telefono (nit, telefono)
    VALUES (%s, %s)
"""

# HU17 (eliminar_empresa) - Primero los teléfonos y luego la empresa.
SQL_ELIMINAR_TELEFONOS_EMPRESA = """
    DELETE FROM empresa_telefono
    WHERE nit = %s
"""

# HU17 (eliminar_empresa) - Falla si la empresa tiene convenios (llave foránea).
SQL_ELIMINAR_EMPRESA = """
    DELETE FROM empresa
    WHERE nit = %s
"""


# ---------------- Funciones de apoyo (HU04) ----------------

def costos_tipos():
    # HU04 - Lista los tipos de consulta con su costo vigente.
    return consultar(SQL_COSTOS)


def obtener_tipo(codigo):
    # Devuelve un tipo de consulta o None.
    filas = consultar(SQL_TIPO_POR_CODIGO, (codigo,))
    return filas[0] if filas else None


def obtener_servicio(codigo):
    # HU11 - Devuelve un servicio (para tomar su costo actual) o None.
    filas = consultar(SQL_SERVICIO_POR_CODIGO, (codigo,))
    return filas[0] if filas else None


# ---------------- CRUD de catálogos (HU17) ----------------

def obtener_telefonos_empresa(nit):
    # HU17 - Teléfonos de una empresa para mostrarlos en el catálogo.
    return consultar(SQL_TELEFONOS_EMPRESA, (nit,))


def listar(catalogo):
    # HU17 - Lista el catálogo pedido. El mapa evita armar SQL dinámico.
    consultas = {
        'aseguradora': SQL_LISTAR_ASEGURADORAS,
        'especialidad': SQL_LISTAR_ESPECIALIDADES,
        'servicio': SQL_LISTAR_SERVICIOS,
        'tipo_consulta': SQL_COSTOS,
        'empresa': SQL_LISTAR_EMPRESAS,
    }
    return consultar(consultas[catalogo])


def crear(catalogo, datos):
    # HU17 - Crea un registro. Si el código o nombre se repite,
    # psycopg2 lanza UniqueViolation y el navegador muestra el mensaje claro.
    if catalogo == 'aseguradora':
        transaccion([(SQL_INSERTAR_ASEGURADORA, (datos[0], datos[1]))])
    elif catalogo == 'especialidad':
        transaccion([(SQL_INSERTAR_ESPECIALIDAD, (datos[0], datos[1]))])
    elif catalogo == 'servicio':
        transaccion([(SQL_INSERTAR_SERVICIO, (datos[0], datos[1], datos[2]))])
    elif catalogo == 'tipo_consulta':
        transaccion([(SQL_INSERTAR_TIPO, (datos[0], datos[1], datos[2], datos[3]))])
    elif catalogo == 'empresa':
        operaciones = [(SQL_INSERTAR_EMPRESA, (datos[0], datos[1]))]
        for telefono in datos[2]:
            operaciones.append((SQL_INSERTAR_TELEFONO_EMPRESA, (datos[0], telefono)))
        transaccion(operaciones)


def actualizar(catalogo, codigo, datos):
    # HU17 - Actualiza el registro del catálogo indicado.
    # Para empresa: datos = [nombre, lista_de_telefonos] (se reemplazan).
    if catalogo == 'aseguradora':
        transaccion([(SQL_ACTUALIZAR_ASEGURADORA, (datos[0], codigo))])
    elif catalogo == 'especialidad':
        transaccion([(SQL_ACTUALIZAR_ESPECIALIDAD, (datos[0], codigo))])
    elif catalogo == 'servicio':
        transaccion([(SQL_ACTUALIZAR_SERVICIO, (datos[0], datos[1], codigo))])
    elif catalogo == 'tipo_consulta':
        transaccion([(SQL_ACTUALIZAR_TIPO, (datos[0], datos[1], datos[2], codigo))])
    elif catalogo == 'empresa':
        operaciones = [(SQL_ACTUALIZAR_EMPRESA, (datos[0], codigo)),
                       (SQL_ELIMINAR_TELEFONOS_EMPRESA, (codigo,))]
        for telefono in datos[1]:
            operaciones.append((SQL_INSERTAR_TELEFONO_EMPRESA, (codigo, telefono)))
        transaccion(operaciones)


def eliminar(catalogo, codigo):
    # HU17 - Borra un registro. Si está en uso, la base lanza
    # ForeignKeyViolation y la aplicación muestra "no se puede eliminar".
    if catalogo == 'aseguradora':
        transaccion([(SQL_ELIMINAR_ASEGURADORA, (codigo,))])
    elif catalogo == 'especialidad':
        transaccion([(SQL_ELIMINAR_ESPECIALIDAD, (codigo,))])
    elif catalogo == 'servicio':
        transaccion([(SQL_ELIMINAR_SERVICIO, (codigo,))])
    elif catalogo == 'tipo_consulta':
        transaccion([(SQL_ELIMINAR_TIPO, (codigo,))])
    elif catalogo == 'empresa':
        transaccion([(SQL_ELIMINAR_TELEFONOS_EMPRESA, (codigo,)),
                     (SQL_ELIMINAR_EMPRESA, (codigo,))])
