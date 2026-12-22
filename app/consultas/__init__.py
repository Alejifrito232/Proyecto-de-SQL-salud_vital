# Paquete de acceso a datos: conexión a PostgreSQL con psycopg2 (sin ORM)
# y dos funciones auxiliares para ejecutar consultas parametrizadas (%s).
# Nada más: la lógica de negocio vive en los módulos pacientes, medicos, etc.
import os

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor

load_dotenv()


def abrir_conexion():
    # Abre una conexión nueva leyendo los datos de acceso del archivo .env.
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', '5432')),
        dbname=os.getenv('DB_NAME', 'salud_vital'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', ''),
    )


def consultar(sql, parametros=()):
    """Ejecuta un SELECT y devuelve las filas como lista de diccionarios."""
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        cursor.execute(sql, parametros)
        filas = cursor.fetchall()
        cursor.close()
        return filas
    finally:
        conexion.close()


def transaccion(operaciones):
    """Ejecuta una lista de (sql, parametros) como una sola transacción:
    commit si todo sale bien, rollback y se propaga el error si algo falla.
    Devuelve el resultado de cada operación (para los INSERT ... RETURNING)."""
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor()
        resultados = []
        for sql, parametros in operaciones:
            cursor.execute(sql, parametros)
            # Solo se lee el resultado cuando la sentencia devuelve filas
            # (INSERT ... RETURNING); los DELETE/UPDATE no devuelven.
            if cursor.description is not None:
                resultados.append(cursor.fetchone())
            else:
                resultados.append(None)
        conexion.commit()
        cursor.close()
        return resultados
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()
