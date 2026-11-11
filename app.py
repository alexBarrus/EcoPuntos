from collections import defaultdict
import os
import secrets
import threading
import time
from functools import wraps

from flask import Flask, Response, flash, redirect, render_template, request, send_from_directory, session, url_for
from pymysql.err import OperationalError

import configuracion
import repositorio as repo

app = Flask(__name__)
app.secret_key = configuracion.CLAVE_SECRETA
# Lax: el navegador no envía la sesión en formularios que vienen de otros sitios.
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

INTENTOS_FALLIDOS_DE_LOGIN = 10
VENTANA_DE_LOGIN = 5 * 60  # segundos
REGISTROS_POR_IP = 10
VENTANA_DE_REGISTRO = 60 * 60  # segundos


@app.errorhandler(OperationalError)
def base_de_datos_no_disponible(_error):
    # Texto simple: renderizar una plantilla volvería a consultar al usuario en la base de datos.
    aviso = "No se pudo conectar con la base de datos. Revisa que MariaDB esté encendido e inténtalo de nuevo."
    return Response(aviso, status=503, mimetype="text/plain")


# ---------------------------------------------------------------------------
# Protección contra abuso
# ---------------------------------------------------------------------------

_eventos = defaultdict(list)
_candado = threading.Lock()


def _limite_excedido(accion, limite, segundos):
    """Revisa cuántas veces hizo esta acción la misma dirección IP dentro de la ventana."""
    clave = (accion, request.remote_addr)
    ahora = time.monotonic()
    with _candado:
        _eventos[clave] = [momento for momento in _eventos[clave] if ahora - momento < segundos]
        return len(_eventos[clave]) >= limite


def _anotar(accion):
    with _candado:
        _eventos[(accion, request.remote_addr)].append(time.monotonic())


def _olvidar(accion):
    with _candado:
        _eventos.pop((accion, request.remote_addr), None)


def token_csrf():
    """Número secreto de esta sesión: otra página web no lo conoce y no puede incluirlo en un formulario."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@app.before_request
def verificar_csrf():
    if request.method != "POST":
        return None
    esperado = session.get("csrf", "")
    recibido = request.form.get("csrf", "")
    if not esperado or not secrets.compare_digest(esperado.encode(), recibido.encode()):
        flash("La página expiró. Inténtalo de nuevo.", "error")
        return redirect(url_for("inicio"))
    return None


@app.after_request
def cabeceras_de_seguridad(respuesta):
    respuesta.headers.setdefault("X-Content-Type-Options", "nosniff")  # no adivinar el tipo de archivo
    respuesta.headers.setdefault("X-Frame-Options", "DENY")  # no permitir meter la app dentro de otra página
    respuesta.headers.setdefault("Referrer-Policy", "same-origin")  # no compartir direcciones internas
    return respuesta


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
    return {"usuario": usuario_actual(), "escritorio": os.environ.get("ECOPUNTOS_ESCRITORIO") == "1",
            "modo_demo": configuracion.MODO_DEMO, "csrf_token": token_csrf}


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
        if _limite_excedido("login", INTENTOS_FALLIDOS_DE_LOGIN, VENTANA_DE_LOGIN):
            flash("Demasiados intentos fallidos. Espera unos minutos e inténtalo de nuevo.", "error")
            return render_template("login.html", correo=request.form.get("correo", ""), fondo=fondo(1)), 429
        usuario = repo.verificar_credenciales(request.form.get("correo", ""), request.form.get("password", ""))
        if usuario:
            _olvidar("login")
            session["usuario_id"] = usuario["id"]
            return redirect(url_for("inicio"))
        _anotar("login")
        flash("El correo o la contraseña no coinciden. Revisa los dos e inténtalo de nuevo.", "error")
    return render_template("login.html", correo=request.form.get("correo", ""), fondo=fondo(1))


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if usuario_actual():
        return redirect(url_for("inicio"))
    # La contraseña nunca se devuelve a la pantalla, aunque haya un error.
    datos = {campo: request.form.get(campo, "") for campo in ("nombre", "correo", "barrio")}
    if request.method == "POST":
        if _limite_excedido("registro", REGISTROS_POR_IP, VENTANA_DE_REGISTRO):
            flash("Se crearon demasiadas cuentas desde esta conexión. Inténtalo más tarde.", "error")
            return render_template("registro.html", datos=datos, contrasena_minima=repo.CONTRASENA_MINIMA,
                                   contrasena_maxima=repo.CONTRASENA_MAXIMA, fondo=fondo(3)), 429
        ok, mensaje = repo.registrar_ciudadano(
            datos["nombre"], datos["correo"], datos["barrio"],
            request.form.get("password", ""), request.form.get("confirmacion", ""),
        )
        if ok:
            _anotar("registro")
            session["usuario_id"] = repo.obtener_usuario_por_correo(datos["correo"])["id"]
            flash(mensaje, "exito")
            return redirect(url_for("inicio"))
        flash(mensaje, "error")
    return render_template("registro.html", datos=datos, contrasena_minima=repo.CONTRASENA_MINIMA,
                           contrasena_maxima=repo.CONTRASENA_MAXIMA, fondo=fondo(3))


@app.route("/logout", methods=["POST"])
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
    return render_template("centros.html", centros=repo.listar_centros(), materiales=repo.listar_materiales(), fondo=fondo(2))


@app.route("/recompensas")
@requiere_rol()
def recompensas():
    # Fondo: el material principal de quien mira (o de la cooperativa si no es ciudadano)
    usuario = usuario_actual()
    principal = repo.material_principal(usuario["id"] if usuario["rol"] == "ciudadano" else None)
    return render_template("recompensas.html", recompensas=repo.listar_recompensas(), fondo=principal)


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


def _entero(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return 0


@app.route("/encargado/entrega", methods=["GET", "POST"])
@requiere_rol("encargado", "admin")
def registrar_entrega():
    usuario = usuario_actual()
    if request.method == "POST":
        lineas = [(material_id, kilos)
                  for material_id, kilos in zip(request.form.getlist("material_id"), request.form.getlist("kilos"))
                  if material_id and kilos]
        correo = request.form.get("correo", "")
        # El encargado solo registra en su centro, aunque el formulario se altere desde el navegador.
        centro_id = usuario["centro_id"] if usuario["rol"] == "encargado" else _entero(request.form.get("centro_id"))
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
        return _pantalla_entrega(usuario, previo)

    return _pantalla_entrega(usuario)


def _pantalla_entrega(usuario, previo=None):
    centros_visibles = repo.listar_centros()
    if usuario["rol"] == "encargado":
        centros_visibles = [c for c in centros_visibles if c["id"] == usuario["centro_id"]]
    return render_template(
        "encargado.html",
        centros=centros_visibles,
        materiales=repo.listar_materiales(),
        ciudadanos=repo.listar_ciudadanos(),
        recientes=repo.ultimas_entregas(8),
        previo=previo,
        kilos_minimos=repo.KILOS_MINIMOS,
        kilos_maximos=repo.KILOS_MAXIMOS,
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
        centros=repo.listar_centros(),
        materiales=repo.listar_materiales(),
        recompensas=repo.listar_recompensas(),
        usuarios=repo.listar_usuarios(),
        fondo=repo.material_principal(),
    )


if __name__ == "__main__":
    # host="0.0.0.0" permite abrirla desde el celular en la misma red Wi-Fi.
    app.run(host="0.0.0.0", port=5000, debug=configuracion.DEPURACION)
