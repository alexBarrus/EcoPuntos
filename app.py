import os
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, send_from_directory, session, url_for

import repositorio as repo

app = Flask(__name__)
app.secret_key = "cambiar-esta-clave-en-produccion"


# ---------------------------------------------------------------------------
# Sesión y permisos
# ---------------------------------------------------------------------------

def usuario_actual():
    if "usuario_id" in session:
        return repo.obtener_usuario(session["usuario_id"])
    return None


def requiere_rol(*roles):
    """Protege una ruta: exige sesión iniciada y, si se indican, uno de los roles."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            usuario = usuario_actual()
            if not usuario:
                return redirect(url_for("login"))
            if roles and usuario["rol"] not in roles:
                flash("No tienes permiso para entrar a esa sección.", "error")
                return redirect(url_for("inicio"))
            return vista(*args, **kwargs)
        return envoltura
    return decorador


@app.context_processor
def variables_globales():
    return {"usuario": usuario_actual(), "escritorio": os.environ.get("ECOPUNTOS_ESCRITORIO") == "1"}


@app.template_filter("fecha")
def formato_fecha(valor):
    return valor.strftime("%d/%m/%Y %H:%M")


@app.template_filter("foto")
def url_foto(material, ancho=1920):
    """URL de la foto de fondo de un material, al ancho pedido."""
    return f"https://images.unsplash.com/{material['foto']}?auto=format&fit=crop&w={ancho}&q=70"


def fondo(material_id):
    """Material cuya foto se usa como fondo de una pantalla."""
    return repo.obtener_material(material_id)


# ---------------------------------------------------------------------------
# PWA (aplicación instalable)
# ---------------------------------------------------------------------------

@app.route("/sw.js")
def service_worker():
    # Se sirve desde la raíz para que el service worker controle toda la app.
    respuesta = send_from_directory(app.static_folder, "js/sw.js", mimetype="application/javascript")
    respuesta.headers["Cache-Control"] = "no-cache"
    return respuesta


@app.route("/offline")
def offline():
    # Esta página se guarda en caché: nunca debe incluir datos de la sesión.
    return render_template("offline.html", usuario=None)


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = repo.obtener_usuario_por_correo(request.form.get("correo", ""))
        if usuario and usuario["password"] == request.form.get("password"):
            session["usuario_id"] = usuario["id"]
            return redirect(url_for("inicio"))
        flash("El correo o la contraseña no coinciden. Revisa los dos e inténtalo de nuevo.", "error")
    return render_template("login.html", correo=request.form.get("correo", ""), fondo=fondo(1))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@requiere_rol()
def inicio():
    usuario = usuario_actual()
    if usuario["rol"] == "admin":
        return redirect(url_for("admin"))
    if usuario["rol"] == "encargado":
        return redirect(url_for("registrar_entrega"))
    return render_template(
        "inicio.html",
        resumen=repo.resumen_usuario(usuario["id"]),
        composicion=repo.kilos_por_material(usuario["id"]),
        grafica=repo.kilos_por_mes(usuario["id"]),
        entregas=repo.entregas_de_usuario(usuario["id"])[:5],
        fondo=repo.material_principal(usuario["id"]),
    )


@app.route("/centros")
@requiere_rol()
def centros():
    return render_template("centros.html", centros=repo.centros, materiales=repo.materiales, fondo=fondo(2))


@app.route("/recompensas")
@requiere_rol()
def recompensas():
    # Fondo: el material principal de quien mira (o de la cooperativa si no es ciudadano)
    usuario = usuario_actual()
    principal = repo.material_principal(usuario["id"] if usuario["rol"] == "ciudadano" else None)
    return render_template("recompensas.html", recompensas=repo.recompensas, fondo=principal)


@app.route("/recompensas/<int:recompensa_id>/canjear", methods=["POST"])
@requiere_rol("ciudadano")
def canjear(recompensa_id):
    ok, mensaje = repo.canjear_recompensa(session["usuario_id"], recompensa_id)
    if ok:
        canje = repo.canjes_de_usuario(session["usuario_id"])[0]
        flash({"recompensa": canje["recompensa"]["nombre"], "costo": canje["recompensa"]["costo"],
               "codigo": canje["codigo"]}, "canje")
    else:
        flash(mensaje, "error")
    return redirect(url_for("recompensas"))


@app.route("/ranking")
@requiere_rol()
def ranking():
    filas = repo.ranking()
    # Fondo: el material principal de quien va en primer lugar
    return render_template("ranking.html", filas=filas, fondo=repo.material_principal(filas[0]["usuario"]["id"]))


@app.route("/perfil")
@requiere_rol("ciudadano")
def perfil():
    usuario_id = session["usuario_id"]
    return render_template(
        "perfil.html",
        resumen=repo.resumen_usuario(usuario_id),
        entregas=repo.entregas_de_usuario(usuario_id),
        canjes=repo.canjes_de_usuario(usuario_id),
        fondo=repo.material_principal(usuario_id),
    )


@app.route("/encargado/entrega", methods=["GET", "POST"])
@requiere_rol("encargado", "admin")
def registrar_entrega():
    usuario = usuario_actual()
    if request.method == "POST":
        lineas = []
        for material_id, kilos in zip(request.form.getlist("material_id"), request.form.getlist("kilos")):
            if material_id and kilos:
                try:
                    lineas.append((int(material_id), float(kilos)))
                except ValueError:
                    pass
        correo = request.form.get("correo", "")
        centro_id = int(request.form.get("centro_id", 0))
        ciudadano = repo.obtener_usuario_por_correo(correo)
        ok, mensaje = repo.registrar_entrega(
            ciudadano["id"] if ciudadano else None,
            centro_id,
            usuario["id"],
            lineas,
        )
        if ok:
            flash(mensaje, "exito")
            return redirect(url_for("registrar_entrega"))
        # Si hubo un error se vuelve a mostrar la boleta con lo capturado, para no perderlo.
        flash(mensaje, "error")
        previo = {"correo": correo, "centro_id": centro_id,
                  "lineas": [{"material_id": m, "kilos": k} for m, k in lineas]}
        return _pantalla_entrega(previo)

    return _pantalla_entrega()


def _pantalla_entrega(previo=None):
    return render_template(
        "encargado.html",
        centros=repo.centros,
        materiales=repo.materiales,
        ciudadanos=repo.listar_ciudadanos(),
        recientes=repo.ultimas_entregas(8),
        previo=previo,
        # Fondo: el material que más se ha recibido en las últimas entregas
        fondo=repo.material_principal_reciente(),
    )


@app.route("/admin")
@requiere_rol("admin")
def admin():
    return render_template(
        "admin.html",
        stats=repo.estadisticas_generales(),
        grafica=repo.kilos_por_mes(),
        centros=repo.centros,
        materiales=repo.materiales,
        recompensas=repo.recompensas,
        usuarios=repo.usuarios,
        fondo=repo.material_principal(),
    )


if __name__ == "__main__":
    # host="0.0.0.0" permite abrirla desde el celular en la misma red Wi-Fi.
    app.run(host="0.0.0.0", port=5000, debug=True)
