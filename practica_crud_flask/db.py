import mysql.connector

CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "academico",
}


def conectar():
    return mysql.connector.connect(**CONFIG)


def _consultar(sql, params=(), uno=False):
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        resultado = cursor.fetchone() if uno else cursor.fetchall()
        conexion.commit()
        return resultado
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def _modificar(sql, params=()):
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        cursor.execute(sql, params)
        conexion.commit()
        return cursor.lastrowid, cursor.rowcount
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def _escapar_like(texto):
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def listar_carreras():
    sql = (
        "SELECT c.id, c.nombre, c.descripcion, COUNT(e.id) AS total_estudiantes "
        "FROM carreras c LEFT JOIN estudiantes e ON e.carrera_id = c.id "
        "GROUP BY c.id, c.nombre, c.descripcion "
        "ORDER BY c.nombre"
    )
    return _consultar(sql)


def obtener_carrera(id_carrera):
    return _consultar(
        "SELECT id, nombre, descripcion FROM carreras WHERE id = %s",
        (id_carrera,), uno=True,
    )


def existe_nombre_carrera(nombre, excluir_id=None):
    if excluir_id is None:
        fila = _consultar("SELECT id FROM carreras WHERE nombre = %s", (nombre,), uno=True)
    else:
        fila = _consultar(
            "SELECT id FROM carreras WHERE nombre = %s AND id <> %s",
            (nombre, excluir_id), uno=True,
        )
    return fila is not None


def crear_carrera(nombre, descripcion):
    nuevo_id, _ = _modificar(
        "INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)",
        (nombre, descripcion),
    )
    return nuevo_id


def actualizar_carrera(id_carrera, nombre, descripcion):
    _modificar(
        "UPDATE carreras SET nombre = %s, descripcion = %s WHERE id = %s",
        (nombre, descripcion, id_carrera),
    )


def eliminar_carrera(id_carrera):
    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM carreras WHERE id = %s", (id_carrera,))
        if cursor.fetchone() is None:
            return "no_existe"
        cursor.execute(
            "SELECT COUNT(*) AS total FROM estudiantes WHERE carrera_id = %s",
            (id_carrera,),
        )
        if cursor.fetchone()["total"] > 0:
            return "con_estudiantes"
        cursor.execute("DELETE FROM carreras WHERE id = %s", (id_carrera,))
        conexion.commit()
        return "ok"
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def listar_estudiantes(busqueda="", carrera_id=None, pagina=1, por_pagina=10):
    condiciones = []
    params = []
    if busqueda:
        patron = "%" + _escapar_like(busqueda) + "%"
        condiciones.append("(e.apellido LIKE %s ESCAPE '\\\\' OR e.correo LIKE %s ESCAPE '\\\\')")
        params.extend([patron, patron])
    if carrera_id is not None:
        condiciones.append("e.carrera_id = %s")
        params.append(carrera_id)
    donde = (" WHERE " + " AND ".join(condiciones)) if condiciones else ""

    total = _consultar(
        "SELECT COUNT(*) AS total FROM estudiantes e" + donde, tuple(params), uno=True
    )["total"]

    desplazamiento = (pagina - 1) * por_pagina
    filas = _consultar(
        "SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id, "
        "c.nombre AS carrera_nombre "
        "FROM estudiantes e INNER JOIN carreras c ON c.id = e.carrera_id"
        + donde +
        " ORDER BY e.apellido, e.nombre LIMIT %s OFFSET %s",
        tuple(params + [por_pagina, desplazamiento]),
    )
    return filas, total


def listar_estudiantes_de_carrera(id_carrera):
    return _consultar(
        "SELECT id, nombre, apellido, correo FROM estudiantes "
        "WHERE carrera_id = %s ORDER BY apellido, nombre",
        (id_carrera,),
    )


def obtener_estudiante(id_estudiante):
    return _consultar(
        "SELECT id, nombre, apellido, correo, carrera_id FROM estudiantes WHERE id = %s",
        (id_estudiante,), uno=True,
    )


def existe_correo(correo, excluir_id=None):
    if excluir_id is None:
        fila = _consultar("SELECT id FROM estudiantes WHERE correo = %s", (correo,), uno=True)
    else:
        fila = _consultar(
            "SELECT id FROM estudiantes WHERE correo = %s AND id <> %s",
            (correo, excluir_id), uno=True,
        )
    return fila is not None


def crear_estudiante(nombre, apellido, correo, carrera_id):
    nuevo_id, _ = _modificar(
        "INSERT INTO estudiantes (nombre, apellido, correo, carrera_id) "
        "VALUES (%s, %s, %s, %s)",
        (nombre, apellido, correo, carrera_id),
    )
    return nuevo_id


def actualizar_estudiante(id_estudiante, nombre, apellido, correo, carrera_id):
    _modificar(
        "UPDATE estudiantes SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s "
        "WHERE id = %s",
        (nombre, apellido, correo, carrera_id, id_estudiante),
    )


def eliminar_estudiante(id_estudiante):
    _, filas = _modificar("DELETE FROM estudiantes WHERE id = %s", (id_estudiante,))
    return filas > 0
