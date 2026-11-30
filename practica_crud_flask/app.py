import math
import re

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from mysql.connector import Error, IntegrityError

import db

app = Flask(__name__)
app.secret_key = "clave-secreta-para-practica"

POR_PAGINA = 10
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$")


def leer_carrera(form):
    return {
        "nombre": form.get("nombre", "").strip(),
        "descripcion": form.get("descripcion", "").strip(),
    }


def validar_carrera(datos, id_actual=None):
    errores = []
    if not datos["nombre"]:
        errores.append("El nombre de la carrera es obligatorio.")
    elif len(datos["nombre"]) > 100:
        errores.append("El nombre de la carrera no puede superar 100 caracteres.")
    elif db.existe_nombre_carrera(datos["nombre"], id_actual):
        errores.append("Ya existe una carrera con ese nombre.")
    if len(datos["descripcion"]) > 255:
        errores.append("La descripción no puede superar 255 caracteres.")
    return errores


def leer_estudiante(form):
    return {
        "nombre": form.get("nombre", "").strip(),
        "apellido": form.get("apellido", "").strip(),
        "correo": form.get("correo", "").strip(),
        "carrera_id": form.get("carrera_id", "").strip(),
    }


def validar_estudiante(datos, id_actual=None):
    errores = []
    if not datos["nombre"]:
        errores.append("El nombre es obligatorio.")
    elif len(datos["nombre"]) > 80:
        errores.append("El nombre no puede superar 80 caracteres.")

    if not datos["apellido"]:
        errores.append("El apellido es obligatorio.")
    elif len(datos["apellido"]) > 80:
        errores.append("El apellido no puede superar 80 caracteres.")

    if not datos["correo"]:
        errores.append("El correo es obligatorio.")
    elif len(datos["correo"]) > 120:
        errores.append("El correo no puede superar 120 caracteres.")
    elif not EMAIL_RE.match(datos["correo"]):
        errores.append("El correo no tiene un formato válido.")
    elif db.existe_correo(datos["correo"], id_actual):
        errores.append("Ya existe un estudiante con ese correo.")

    if not datos["carrera_id"]:
        errores.append("Debe elegir una carrera.")
    elif not datos["carrera_id"].isdigit() or db.obtener_carrera(int(datos["carrera_id"])) is None:
        errores.append("La carrera elegida no existe.")
    return errores


@app.errorhandler(404)
def pagina_no_encontrada(error):
    return render_template("404.html"), 404


@app.errorhandler(Error)
def error_base_de_datos(error):
    return (
        "<h1>Error de base de datos</h1>"
        "<p>No se pudo completar la operación. Verifique que MySQL esté iniciado "
        "en XAMPP y que exista la base <b>academico</b>.</p>",
        500,
    )


@app.route("/")
def inicio():
    return redirect(url_for("listar_carreras"))


@app.route("/carreras")
def listar_carreras():
    return render_template("carreras/lista.html", carreras=db.listar_carreras())


@app.route("/carreras/<int:id>")
def detalle_carrera(id):
    carrera = db.obtener_carrera(id)
    if carrera is None:
        abort(404)
    estudiantes = db.listar_estudiantes_de_carrera(id)
    return render_template("carreras/detalle.html", carrera=carrera, estudiantes=estudiantes)


@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    datos = {"nombre": "", "descripcion": ""}
    if request.method == "POST":
        datos = leer_carrera(request.form)
        try:
            errores = validar_carrera(datos)
            if not errores:
                db.crear_carrera(datos["nombre"], datos["descripcion"])
                flash("Carrera creada correctamente.", "success")
                return redirect(url_for("listar_carreras"))
        except IntegrityError:
            errores = ["Ya existe una carrera con ese nombre."]
        except Error as e:
            errores = [f"Error de base de datos: {e}"]
        for mensaje in errores:
            flash(mensaje, "danger")
    return render_template(
        "carreras/form.html", carrera=datos, titulo="Nueva carrera",
        accion=url_for("crear_carrera"),
    )


@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    existente = db.obtener_carrera(id)
    if existente is None:
        abort(404)
    datos = {"nombre": existente["nombre"], "descripcion": existente["descripcion"] or ""}
    if request.method == "POST":
        datos = leer_carrera(request.form)
        try:
            errores = validar_carrera(datos, id)
            if not errores:
                db.actualizar_carrera(id, datos["nombre"], datos["descripcion"])
                flash("Carrera actualizada correctamente.", "success")
                return redirect(url_for("listar_carreras"))
        except IntegrityError:
            errores = ["Ya existe una carrera con ese nombre."]
        except Error as e:
            errores = [f"Error de base de datos: {e}"]
        for mensaje in errores:
            flash(mensaje, "danger")
    return render_template(
        "carreras/form.html", carrera=datos, titulo="Editar carrera",
        accion=url_for("editar_carrera", id=id),
    )


@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    try:
        resultado = db.eliminar_carrera(id)
    except Error as e:
        flash(f"Error de base de datos: {e}", "danger")
    else:
        if resultado == "ok":
            flash("Carrera eliminada correctamente.", "success")
        elif resultado == "con_estudiantes":
            flash("No se puede eliminar la carrera porque tiene estudiantes.", "warning")
        else:
            flash("La carrera no existe.", "danger")
    return redirect(url_for("listar_carreras"))


@app.route("/estudiantes")
def listar_estudiantes():
    busqueda = request.args.get("q", "").strip()
    carrera_arg = request.args.get("carrera_id", "").strip()
    carrera_id = int(carrera_arg) if carrera_arg.isdigit() else None
    pagina = request.args.get("pagina", "1")
    pagina = int(pagina) if pagina.isdigit() and int(pagina) > 0 else 1

    _, total = db.listar_estudiantes(busqueda, carrera_id, 1, 1)
    total_paginas = max(1, math.ceil(total / POR_PAGINA))
    pagina = min(pagina, total_paginas)
    estudiantes, total = db.listar_estudiantes(busqueda, carrera_id, pagina, POR_PAGINA)

    return render_template(
        "estudiantes/lista.html",
        estudiantes=estudiantes,
        carreras=db.listar_carreras(),
        q=busqueda,
        carrera_id=carrera_id,
        pagina=pagina,
        total_paginas=total_paginas,
        total=total,
    )


@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    datos = {"nombre": "", "apellido": "", "correo": "", "carrera_id": ""}
    if request.method == "POST":
        datos = leer_estudiante(request.form)
        try:
            errores = validar_estudiante(datos)
            if not errores:
                db.crear_estudiante(
                    datos["nombre"], datos["apellido"], datos["correo"], int(datos["carrera_id"])
                )
                flash("Estudiante creado correctamente.", "success")
                return redirect(url_for("listar_estudiantes"))
        except IntegrityError:
            errores = ["Ya existe un estudiante con ese correo."]
        except Error as e:
            errores = [f"Error de base de datos: {e}"]
        for mensaje in errores:
            flash(mensaje, "danger")
    return render_template(
        "estudiantes/form.html", estudiante=datos, carreras=db.listar_carreras(),
        titulo="Nuevo estudiante", accion=url_for("crear_estudiante"),
    )


@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    existente = db.obtener_estudiante(id)
    if existente is None:
        abort(404)
    datos = {
        "nombre": existente["nombre"],
        "apellido": existente["apellido"],
        "correo": existente["correo"],
        "carrera_id": str(existente["carrera_id"]),
    }
    if request.method == "POST":
        datos = leer_estudiante(request.form)
        try:
            errores = validar_estudiante(datos, id)
            if not errores:
                db.actualizar_estudiante(
                    id, datos["nombre"], datos["apellido"], datos["correo"], int(datos["carrera_id"])
                )
                flash("Estudiante actualizado correctamente.", "success")
                return redirect(url_for("listar_estudiantes"))
        except IntegrityError:
            errores = ["Ya existe un estudiante con ese correo."]
        except Error as e:
            errores = [f"Error de base de datos: {e}"]
        for mensaje in errores:
            flash(mensaje, "danger")
    return render_template(
        "estudiantes/form.html", estudiante=datos, carreras=db.listar_carreras(),
        titulo="Editar estudiante", accion=url_for("editar_estudiante", id=id),
    )


@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    try:
        if db.eliminar_estudiante(id):
            flash("Estudiante eliminado correctamente.", "success")
        else:
            flash("El estudiante no existe.", "danger")
    except Error as e:
        flash(f"Error de base de datos: {e}", "danger")
    return redirect(url_for("listar_estudiantes"))


if __name__ == "__main__":
    app.run(debug=True)
