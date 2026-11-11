"""
Capa de datos de EcoPuntos: toda la comunicación con MariaDB pasa por aquí.

Regla de seguridad: los valores nunca se pegan dentro del texto SQL.
Siempre van aparte, con %s, para que PyMySQL los escape y evite la inyección SQL.
"""

from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
import re
import secrets

import pymysql
from pymysql.cursors import DictCursor
from werkzeug.security import check_password_hash, generate_password_hash

import configuracion

KILOS_MINIMOS = Decimal("0.1")
KILOS_MAXIMOS = Decimal("100")

CONTRASENA_MINIMA = 8
CONTRASENA_MAXIMA = 128  # calcular el hash de un texto enorme gastaría demasiada memoria
_FORMATO_CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
_ERROR_CORREO_REPETIDO = 1062  # código de MariaDB para un valor UNIQUE repetido
_RECHAZO_DE_LA_BASE = 1644  # código de MariaDB para un SIGNAL de un procedimiento

_TODAS = 1_000_000  # LIMIT para cuando se quieren todas las filas

# Las plantillas ya usan estos nombres (id, lat, autor...), por eso las columnas se renombran con AS.
_COLUMNAS_USUARIO = "u.id_usuario AS id, u.nombre, u.correo, u.rol, u.puntos, u.barrio, u.id_centro AS centro_id"
_COLUMNAS_MATERIAL = ("m.id_material AS id, m.nombre, m.puntos_por_kg, m.co2_por_kg, m.color, m.icono, "
                      "m.foto, m.autor_foto AS autor")

# Se compara contra este hash cuando el correo no existe, para que el login tarde lo mismo en ambos casos.
_HASH_FALSO = generate_password_hash("cuenta-inexistente")


class _Rechazo(Exception):
    """Una regla del negocio no se cumplió: se cancela la operación y se avisa a la persona."""


# ---------------------------------------------------------------------------
# Conexión
# ---------------------------------------------------------------------------

def _conectar():
    # DictCursor entrega cada fila como diccionario: fila["nombre"] en vez de fila[1].
    return pymysql.connect(**configuracion.BASE_DE_DATOS, charset="utf8mb4", cursorclass=DictCursor)


def _consultar(sql, parametros=None):
    """Ejecuta un SELECT y devuelve todas las filas."""
    with _conectar() as conexion, conexion.cursor() as cursor:
        cursor.execute(sql, parametros)
        return cursor.fetchall()


def _consultar_uno(sql, parametros=None):
    filas = _consultar(sql, parametros)
    return filas[0] if filas else None


def _llamar(llamada, parametros, salida=None):
    """
    Ejecuta un procedimiento almacenado. salida es el SELECT que lee sus variables OUT.
    Cuando una regla del procedimiento no se cumple (SIGNAL), lo convierte en un _Rechazo.
    """
    try:
        with _conectar() as conexion, conexion.cursor() as cursor:
            cursor.execute(llamada, parametros)
            if salida:
                cursor.execute(salida)
                return cursor.fetchone()
    except pymysql.err.OperationalError as error:
        if error.args[0] == _RECHAZO_DE_LA_BASE:
            raise _Rechazo(error.args[1])
        raise


def _numero(valor):
    """MariaDB entrega los DECIMAL como Decimal; las pantallas y las gráficas usan números normales."""
    valor = float(valor)
    return int(valor) if valor.is_integer() else valor


def _material(fila):
    return {**fila, "puntos_por_kg": _numero(fila["puntos_por_kg"]), "co2_por_kg": _numero(fila["co2_por_kg"])}


# ---------------------------------------------------------------------------
# Usuarios
# ---------------------------------------------------------------------------

def obtener_usuario(usuario_id):
    return _consultar_uno(f"SELECT {_COLUMNAS_USUARIO} FROM usuarios u WHERE u.id_usuario = %s", (usuario_id,))


def obtener_usuario_por_correo(correo):
    return _consultar_uno(f"SELECT {_COLUMNAS_USUARIO} FROM usuarios u WHERE u.correo = %s", (correo.strip().lower(),))


def verificar_credenciales(correo, contrasena):
    """Devuelve el usuario si la contraseña coincide con su hash; si no, None."""
    fila = _consultar_uno("SELECT id_usuario, password_hash FROM usuarios WHERE correo = %s", (correo.strip().lower(),))
    coincide = check_password_hash(fila["password_hash"] if fila else _HASH_FALSO, contrasena)
    return obtener_usuario(fila["id_usuario"]) if fila and coincide else None


def listar_usuarios():
    return _consultar(f"SELECT {_COLUMNAS_USUARIO} FROM usuarios u ORDER BY u.id_usuario")


def listar_ciudadanos():
    return _consultar(f"SELECT {_COLUMNAS_USUARIO} FROM usuarios u WHERE u.rol = 'ciudadano' ORDER BY u.id_usuario")


def registrar_ciudadano(nombre, correo, barrio, contrasena, confirmacion):
    """
    Crea una cuenta nueva y devuelve (ok, mensaje).
    El rol y los puntos los fija sp_registrar_ciudadano: un registro público nunca crea encargados ni admins.
    """
    nombre = " ".join(nombre.split())
    barrio = " ".join(barrio.split())
    correo = correo.strip().lower()

    if not 2 <= len(nombre) <= 100:
        return False, "Escribe tu nombre, entre 2 y 100 caracteres."
    if len(correo) > 150 or not _FORMATO_CORREO.fullmatch(correo):
        return False, "Escribe un correo válido, por ejemplo nombre@correo.com."
    if not 2 <= len(barrio) <= 80:
        return False, "Escribe tu barrio, entre 2 y 80 caracteres."
    if not CONTRASENA_MINIMA <= len(contrasena) <= CONTRASENA_MAXIMA:
        return False, f"La contraseña debe tener entre {CONTRASENA_MINIMA} y {CONTRASENA_MAXIMA} caracteres."
    if contrasena != confirmacion:
        return False, "Las contraseñas no coinciden. Escríbelas de nuevo."

    try:
        _llamar("CALL sp_registrar_ciudadano(%s, %s, %s, %s)",
                (nombre, correo, generate_password_hash(contrasena), barrio))
    except pymysql.err.IntegrityError as error:
        # El UNIQUE de la tabla lo detecta aunque dos personas se registren al mismo tiempo.
        if error.args[0] == _ERROR_CORREO_REPETIDO:
            return False, "Ya existe una cuenta con ese correo. Inicia sesión o usa otro."
        raise
    return True, f"¡Bienvenido a EcoPuntos, {nombre}! Tu cuenta ya está lista."


# ---------------------------------------------------------------------------
# Catálogos
# ---------------------------------------------------------------------------

def listar_materiales():
    return [_material(f) for f in _consultar(f"SELECT {_COLUMNAS_MATERIAL} FROM materiales m ORDER BY m.id_material")]


def obtener_material(material_id):
    fila = _consultar_uno(f"SELECT {_COLUMNAS_MATERIAL} FROM materiales m WHERE m.id_material = %s", (material_id,))
    return _material(fila) if fila else None


def listar_centros():
    centros = _consultar("""
        SELECT id_centro AS id, nombre, direccion, latitud AS lat, longitud AS lng, horario, telefono
        FROM centros ORDER BY id_centro
    """)
    aceptados = _consultar("SELECT id_centro, id_material FROM centro_material ORDER BY id_material")
    for centro in centros:
        centro["lat"], centro["lng"] = float(centro["lat"]), float(centro["lng"])
        centro["materiales"] = [a["id_material"] for a in aceptados if a["id_centro"] == centro["id"]]
    return centros


def listar_recompensas():
    return _consultar("""
        SELECT id_recompensa AS id, nombre, descripcion, costo, stock, icono
        FROM recompensas ORDER BY id_recompensa
    """)


# ---------------------------------------------------------------------------
# Entregas y canjes
# ---------------------------------------------------------------------------

def _entregas(usuario_id=None, limite=_TODAS):
    encabezados = _consultar("""
        SELECT e.id_entrega AS id, e.fecha, c.nombre AS centro, u.nombre AS ciudadano
        FROM entregas e
        JOIN centros c ON c.id_centro = e.id_centro
        JOIN usuarios u ON u.id_usuario = e.id_ciudadano
        WHERE (%s IS NULL OR e.id_ciudadano = %s)
        ORDER BY e.fecha DESC, e.id_entrega DESC
        LIMIT %s
    """, (usuario_id, usuario_id, limite))
    if not encabezados:
        return []

    # Un %s por cada id: IN (%s, %s, %s). Los valores siguen yendo aparte.
    marcadores = ", ".join(["%s"] * len(encabezados))
    detalles = _consultar(f"""
        SELECT d.id_entrega, d.kilos, d.puntos, m.nombre, m.color
        FROM detalle_entrega d
        JOIN materiales m ON m.id_material = d.id_material
        WHERE d.id_entrega IN ({marcadores})
        ORDER BY m.id_material
    """, [e["id"] for e in encabezados])

    resultado = []
    for e in encabezados:
        propios = [d for d in detalles if d["id_entrega"] == e["id"]]
        resultado.append({
            "id": e["id"],
            "fecha": e["fecha"],
            "usuario": {"nombre": e["ciudadano"]},
            "centro": {"nombre": e["centro"]},
            "kilos": round(float(sum(d["kilos"] for d in propios)), 1),
            "puntos": sum(d["puntos"] for d in propios),
            "materiales": [{"nombre": d["nombre"], "color": d["color"]} for d in propios],
        })
    return resultado


def entregas_de_usuario(usuario_id):
    return _entregas(usuario_id)


def ultimas_entregas(cantidad=10):
    return _entregas(limite=cantidad)


def canjes_de_usuario(usuario_id):
    filas = _consultar("""
        SELECT c.id_canje AS id, c.fecha, c.codigo, c.puntos_gastados, r.nombre, r.icono
        FROM canjes c
        JOIN recompensas r ON r.id_recompensa = c.id_recompensa
        WHERE c.id_ciudadano = %s
        ORDER BY c.fecha DESC, c.id_canje DESC
    """, (usuario_id,))
    # "costo" es lo que se pagó en ese momento, aunque hoy la recompensa cueste otra cosa.
    return [{"id": f["id"], "fecha": f["fecha"], "codigo": f["codigo"],
             "recompensa": {"nombre": f["nombre"], "icono": f["icono"], "costo": f["puntos_gastados"]}}
            for f in filas]


# ---------------------------------------------------------------------------
# Estadísticas
# ---------------------------------------------------------------------------

def ranking():
    filas = _consultar("""
        SELECT id_usuario AS id, nombre, puntos, barrio, kilos, puntos_ganados, co2
        FROM vw_ranking
        ORDER BY kilos DESC, id_usuario
    """)
    return [{
        "usuario": {clave: f[clave] for clave in ("id", "nombre", "puntos", "barrio")},
        "kilos": round(float(f["kilos"]), 1),
        "puntos_ganados": int(f["puntos_ganados"]),
        "co2": round(float(f["co2"]), 1),
    } for f in filas]


def resumen_usuario(usuario_id):
    fila = _consultar_uno("""
        SELECT COUNT(DISTINCT e.id_entrega) AS entregas,
               COALESCE(SUM(d.kilos), 0) AS kilos,
               COALESCE(SUM(d.kilos * m.co2_por_kg), 0) AS co2
        FROM entregas e
        JOIN detalle_entrega d ON d.id_entrega = e.id_entrega
        JOIN materiales m ON m.id_material = d.id_material
        WHERE e.id_ciudadano = %s
    """, (usuario_id,))
    tabla = ranking()
    return {
        "entregas": fila["entregas"],
        "kilos": round(float(fila["kilos"]), 1),
        "co2": round(float(fila["co2"]), 1),
        "participantes": len(tabla),
        "posicion": next((i + 1 for i, f in enumerate(tabla) if f["usuario"]["id"] == usuario_id), None),
    }


def kilos_por_material(usuario_id=None):
    """Composición de lo reciclado: kilos y porcentaje por material."""
    filas = _consultar(f"""
        SELECT {_COLUMNAS_MATERIAL}, COALESCE(t.kilos, 0) AS kilos
        FROM materiales m
        LEFT JOIN (
            SELECT d.id_material, SUM(d.kilos) AS kilos
            FROM detalle_entrega d
            JOIN entregas e ON e.id_entrega = d.id_entrega
            WHERE (%s IS NULL OR e.id_ciudadano = %s)
            GROUP BY d.id_material
        ) t ON t.id_material = m.id_material
        ORDER BY kilos DESC, m.id_material
    """, (usuario_id, usuario_id))
    total = float(sum(f["kilos"] for f in filas)) or 1
    return [{
        "material": _material({k: v for k, v in f.items() if k != "kilos"}),
        "kilos": round(float(f["kilos"]), 1),
        "porcentaje": round(float(f["kilos"]) / total * 100, 1),
    } for f in filas]


def material_principal(usuario_id=None):
    """El material con más kilos: su foto es el fondo de la pantalla."""
    composicion = kilos_por_material(usuario_id)
    return composicion[0]["material"] if composicion[0]["kilos"] > 0 else obtener_material(2)


def material_principal_reciente(cantidad=20):
    """El material con más kilos en las últimas entregas registradas."""
    fila = _consultar_uno("""
        SELECT d.id_material
        FROM detalle_entrega d
        JOIN (SELECT id_entrega FROM entregas ORDER BY fecha DESC, id_entrega DESC LIMIT %s) r
          ON r.id_entrega = d.id_entrega
        GROUP BY d.id_material
        ORDER BY SUM(d.kilos) DESC
        LIMIT 1
    """, (cantidad,))
    return obtener_material(fila["id_material"] if fila else 2)


def kilos_por_mes(usuario_id=None, meses=6):
    """Datos para la gráfica: kilos por material en los últimos meses."""
    hoy = datetime.now()
    claves = []
    for i in range(meses - 1, -1, -1):
        anio, mes = hoy.year, hoy.month - i
        while mes <= 0:
            mes += 12
            anio -= 1
        claves.append((anio, mes))

    filas = _consultar("""
        SELECT YEAR(e.fecha) AS anio, MONTH(e.fecha) AS mes, d.id_material, SUM(d.kilos) AS kilos
        FROM entregas e
        JOIN detalle_entrega d ON d.id_entrega = e.id_entrega
        WHERE e.fecha >= %s AND (%s IS NULL OR e.id_ciudadano = %s)
        GROUP BY anio, mes, d.id_material
    """, (datetime(claves[0][0], claves[0][1], 1), usuario_id, usuario_id))

    materiales = listar_materiales()
    series = {m["id"]: [0.0] * meses for m in materiales}
    for f in filas:
        if (f["anio"], f["mes"]) in claves:
            series[f["id_material"]][claves.index((f["anio"], f["mes"]))] = round(float(f["kilos"]), 1)

    nombres_mes = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    return {
        "etiquetas": [nombres_mes[m - 1] for _, m in claves],
        "series": [{"nombre": m["nombre"], "color": m["color"], "datos": series[m["id"]]} for m in materiales],
    }


def estadisticas_generales():
    fila = _consultar_uno("""
        SELECT (SELECT COUNT(*) FROM usuarios WHERE rol = 'ciudadano') AS usuarios,
               (SELECT COUNT(*) FROM centros) AS centros,
               (SELECT COUNT(*) FROM entregas) AS entregas,
               (SELECT COUNT(*) FROM canjes) AS canjes,
               (SELECT COALESCE(SUM(kilos), 0) FROM detalle_entrega) AS kilos,
               (SELECT COALESCE(SUM(d.kilos * m.co2_por_kg), 0)
                FROM detalle_entrega d JOIN materiales m ON m.id_material = d.id_material) AS co2
    """)
    return {**fila, "kilos": round(float(fila["kilos"]), 1), "co2": round(float(fila["co2"]), 1),
            "por_material": kilos_por_material()}


# ---------------------------------------------------------------------------
# Operaciones
# ---------------------------------------------------------------------------

def _normalizar_lineas(lineas):
    """
    Revisa lo que llegó del navegador, que siempre se puede alterar.
    Devuelve {material_id: kilos}; si un material viene repetido, suma sus kilos antes de aplicar el límite.
    """
    limite = f"Los kilos de cada material deben estar entre {KILOS_MINIMOS} y {KILOS_MAXIMOS}."
    totales = {}
    for material_id, texto_kilos in lineas:
        try:
            material_id = int(material_id)
            kilos = Decimal(str(texto_kilos))
        except (ValueError, TypeError, InvalidOperation):
            raise _Rechazo("Revisa los materiales y los kilos: hay un valor que no es válido.")
        if not kilos.is_finite() or kilos < KILOS_MINIMOS:
            raise _Rechazo(limite)
        totales[material_id] = totales.get(material_id, Decimal(0)) + kilos

    if not totales:
        raise _Rechazo("Agrega al menos un material con sus kilos.")
    if any(kilos > KILOS_MAXIMOS for kilos in totales.values()):
        raise _Rechazo(limite)
    return {material_id: kilos.quantize(Decimal("0.01")) for material_id, kilos in totales.items()}


def registrar_entrega(usuario_id, centro_id, encargado_id, lineas):
    """lineas: lista de (material_id, kilos). Devuelve (ok, mensaje). Las reglas viven en sp_registrar_entrega."""
    try:
        totales = _normalizar_lineas(lineas)
        lineas_json = json.dumps([{"material": m, "kilos": str(k)} for m, k in totales.items()])
        resultado = _llamar(
            "CALL sp_registrar_entrega(%s, %s, %s, %s, @puntos, @nombre)",
            (usuario_id, encargado_id, centro_id, lineas_json),
            "SELECT @puntos AS puntos, @nombre AS nombre",
        )
        return True, f"Entrega registrada: {resultado['nombre']} ganó {resultado['puntos']} puntos."
    except _Rechazo as rechazo:
        return False, str(rechazo)


def canjear_recompensa(usuario_id, recompensa_id):
    """Devuelve (ok, mensaje). Las reglas viven en sp_canjear_recompensa."""
    try:
        codigo = f"ECO-{secrets.token_hex(4).upper()}"
        _llamar("CALL sp_canjear_recompensa(%s, %s, %s)", (usuario_id, recompensa_id, codigo))
        return True, f"¡Canje exitoso! Tu código es {codigo}."
    except _Rechazo as rechazo:
        return False, str(rechazo)
