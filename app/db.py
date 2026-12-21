# Conexión a PostgreSQL con psycopg2 (sin ORM).
# Solo tres funciones auxiliares:
#   abrir_conexion() -> una conexión nueva
#   consultar()      -> para SELECT: devuelve una lista de filas (diccionarios)
#   transaccion()    -> para INSERT/UPDATE: todo junto, con commit o rollback
import os

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor

load_dotenv()


def abrir_conexion():
    # Lee los datos de acceso desde las variables de entorno del archivo .env.
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', '5432')),
        dbname=os.getenv('DB_NAME', 'salud_vital'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', ''),
    )


def consultar(sql, parametros=()):
    """Ejecuta un SELECT y devuelve las filas como lista de diccionarios.
    Las comillas simples del SQL son fijas; los datos entran por parametros."""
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
    """Ejecuta una lista de (sql, parametros) como una sola transaccion:
    si todo sale bien hace commit; si algo falla, rollback y se propaga el error.
    Devuelve el resultado de cada operacion (para los INSERT ... RETURNING)."""
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor()
        resultados = []
        for sql, parametros in operaciones:
            cursor.execute(sql, parametros)
            # Solo se lee el resultado cuando la sentencia devuelve filas
            # (por ejemplo los INSERT ... RETURNING); los DELETE no devuelven.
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
