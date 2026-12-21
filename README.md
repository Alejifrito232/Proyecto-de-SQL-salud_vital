# Centro Médico "Salud Vital" — Aplicación Web + Scripts SQL

Proyecto final de **Bases de Datos** (Universidad del Valle, Tuluá).
Aplicación **Flask + PostgreSQL** con psycopg2 puro (sin ORM). Todas las consultas
son **sencillas, parametrizadas y explicables**, pensadas para la sustentación oral.

Coherente con el **informe de la Segunda Entrega**: mismo esquema relacional, mismo
DDL y las mismas historias de usuario **HU01–HU22**.

---

## 1. Requisitos

- Python 3.10 o superior.
- PostgreSQL 16 (probado también sobre 18, el DDL es estándar).
- Cliente `psql` o pgAdmin para cargar los scripts.

---

## 2. Instalar y ejecutar (paso a paso)

### a) Crear la base de datos y cargar el esquema y los datos

```bash
psql -U postgres -c "CREATE DATABASE salud_vital"
psql -U postgres -d salud_vital -f sql/01_ddl.sql
psql -U postgres -d salud_vital -f sql/02_datos.sql
```

> En Windows, si tu contraseña es `root`, antes de cada comando hace:
> `set PGPASSWORD=root` (CMD) o `$env:PGPASSWORD='root'` (PowerShell).

### b) Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### c) Configurar la conexión

Copia `.env.example` a `.env` y completa tus datos:

```bash
copy .env.example .env      # Windows
cp .env.example .env        # Linux/Mac
```

Variables: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `SECRET_KEY`.

### d) Arrancar la aplicación

```bash
python app/app.py
```

Abre en el navegador: **http://127.0.0.1:5000**

---

## 3. Usuarios de prueba (login — HU01)

La autenticación es un aspecto técnico del sistema, **no** una tabla en la base de
datos (el informe eliminó la entidad USUARIO). Los usuarios están definidos en
`app/auth.py` y la contraseña se guarda como hash de werkzeug (nunca en texto plano).

| Usuario     | Contraseña    | Rol            | Acceso       |
|-------------|---------------|----------------|--------------|
| `recepcion` | `salud123`    | recepcionista  | HU01–HU13    |
| `admin`     | `admin123`    | administrador  | HU14–HU17    |
| `director`  | `director123` | director       | HU18–HU22    |

Para generar un hash nuevo de otra contraseña:

```bash
python -c "from werkzeug.security import generate_password_hash as g; print(g('mi_clave'))"
```

---

## 4. Prueba de humo (verificación automática)

Con la base ya cargada, desde la carpeta raíz del repositorio:

```bash
python probar_todo.py
```

Llama **todas** las funciones de los módulos (usuarios, costos, descuentos,
disponibilidad, agendar con cruce rechazado, cancelar, llegada, turno, cargo,
factura, deuda y los reportes HU18–HU22) y muestra `OK`/`FALLO`. Debe terminar con
**0 fallos**. Usa datos de prueba propios (ids `TEST...`) que borra al final, así
deja intacta la base de la demostración.

---

## 5. Estructura del proyecto

```
aplicacion-bd/
├── sql/
│   ├── 01_ddl.sql                  # DDL del informe (idéntico a la sección 6)
│   ├── 02_datos.sql                # datos de prueba (fechas relativas a hoy)
│   ├── 03_consultas_referencia.sql # copia de TODAS las consultas de la app
│   └── generar_referencia.py       # copia a 03_... las SQL_* de app/consultas
├── app/
│   ├── app.py                      # rutas Flask
│   ├── db.py                       # conexión psycopg2 + consultar/transaccion
│   ├── auth.py                     # login por rol + decorador
│   ├── consultas/                  # un módulo por área con sus SQL_*
│   ├── templates/                  # Jinja2 (HTML simple)
│   └── static/style.css
├── probar_todo.py
├── requirements.txt
├── .env.example
├── README.md
└── MAPA_HU.md                      # HU → ruta → función → consulta
```

Actualizar la copia de consultas si cambias el código (el script no escribe SQL,
solo copia las constantes `SQL_*` que el equipo escribió a mano):

```bash
python sql/generar_referencia.py
```

---

## 6. Cómo está organizado el SQL (para sustentar)

- Cada consulta vive en `app/consultas/*.py` como constante `SQL_*`, siempre fija,
  con marcadores `%s` y sus parámetros separados (`cursor.execute(sql, parametros)`).
- Nunca se arma SQL con `f"..."`, `.format()` ni `+` con datos.
- Los filtros opcionales usan el patrón `AND (%s = '' OR columna = %s)`.
- Las operaciones de varias tablas (guardar paciente, facturar) se hacen en **una
  transacción** con `transaccion([...])` (commit al final, rollback si falla).
- `MAPA_HU.md` relaciona cada historia con su ruta, su función y su consulta.
