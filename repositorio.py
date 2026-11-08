"""
Capa de datos de EcoPuntos.

Por ahora todo vive en memoria (listas de Python con datos de prueba).
Cuando la base de datos MariaDB esté lista, solo se reemplaza el cuerpo
de estas funciones por consultas con PyMySQL; app.py y las plantillas
no necesitan cambiar.
"""

from datetime import datetime, timedelta
import random

# ---------------------------------------------------------------------------
# Datos de prueba
# ---------------------------------------------------------------------------

materiales = [
    # Los colores siguen el código de los contenedores de separación.
    # "foto" es la imagen de fondo del material (Unsplash, licencia gratuita); "autor" es su crédito.
    {"id": 1, "nombre": "Plástico PET", "puntos_por_kg": 10, "co2_por_kg": 1.5, "color": "#4F8BE8", "icono": "🧴",
     "foto": "photo-1756362399416-503694e40cf5", "autor": "Engin Akyurt"},
    {"id": 2, "nombre": "Papel y cartón", "puntos_por_kg": 5, "co2_por_kg": 0.9, "color": "#C99A5B", "icono": "📦",
     "foto": "photo-1781243680823-aae6c7f1ff12", "autor": "popandzebra"},
    {"id": 3, "nombre": "Vidrio", "puntos_por_kg": 4, "co2_por_kg": 0.3, "color": "#4FAE6E", "icono": "🍾",
     "foto": "photo-1481761289552-381112059e05", "autor": "travelwithlace"},
    {"id": 4, "nombre": "Aluminio", "puntos_por_kg": 20, "co2_por_kg": 9.0, "color": "#A3ADB5", "icono": "🥫",
     "foto": "photo-1721622248651-6189e9663ab1", "autor": "Engin Akyurt"},
    {"id": 5, "nombre": "Electrónicos", "puntos_por_kg": 25, "co2_por_kg": 2.0, "color": "#E8693A", "icono": "🔌",
     "foto": "photo-1717667745934-53091623e8ee", "autor": "Nathan Cima"},
]

# Coordenadas de ejemplo: cámbialas por las de tu ciudad.
centros = [
    {"id": 1, "nombre": "Centro Verde Norte", "direccion": "Av. Principal 120", "lat": 19.4520, "lng": -99.1400,
     "horario": "Lun-Sáb 8:00-18:00", "telefono": "555-0101", "materiales": [1, 2, 3, 4]},
    {"id": 2, "nombre": "EcoAcopio Central", "direccion": "Calle Reforma 45", "lat": 19.4326, "lng": -99.1332,
     "horario": "Lun-Vie 9:00-17:00", "telefono": "555-0102", "materiales": [1, 2, 3, 4, 5]},
    {"id": 3, "nombre": "Punto Limpio Sur", "direccion": "Blvd. del Parque 300", "lat": 19.4100, "lng": -99.1500,
     "horario": "Mar-Dom 7:00-15:00", "telefono": "555-0103", "materiales": [1, 3]},
    {"id": 4, "nombre": "Recicla+ Oriente", "direccion": "Av. Las Flores 88", "lat": 19.4300, "lng": -99.1000,
     "horario": "Lun-Sáb 10:00-19:00", "telefono": "555-0104", "materiales": [2, 4, 5]},
    {"id": 5, "nombre": "Eco Barrio Poniente", "direccion": "Calle Olivo 12", "lat": 19.4400, "lng": -99.1800,
     "horario": "Lun-Vie 8:00-14:00", "telefono": "555-0105", "materiales": [1, 2]},
]

# Las contraseñas están en texto plano SOLO porque son datos de prueba.
# En la base de datos real se guardarán como hash.
usuarios = [
    {"id": 1, "nombre": "Administrador General", "correo": "admin@ecopuntos.org", "password": "admin123",
     "rol": "admin", "puntos": 0, "barrio": "—", "centro_id": None},
    {"id": 2, "nombre": "Carlos Ramírez", "correo": "encargado@ecopuntos.org", "password": "encargado123",
     "rol": "encargado", "puntos": 0, "barrio": "Centro", "centro_id": 2},
    {"id": 3, "nombre": "Ana López", "correo": "ana@correo.com", "password": "ana123",
     "rol": "ciudadano", "puntos": 0, "barrio": "Norte", "centro_id": None},
    {"id": 4, "nombre": "Luis Martínez", "correo": "luis@correo.com", "password": "luis123",
     "rol": "ciudadano", "puntos": 0, "barrio": "Sur", "centro_id": None},
    {"id": 5, "nombre": "María Fernández", "correo": "maria@correo.com", "password": "maria123",
     "rol": "ciudadano", "puntos": 0, "barrio": "Centro", "centro_id": None},
    {"id": 6, "nombre": "Jorge Castillo", "correo": "jorge@correo.com", "password": "jorge123",
     "rol": "ciudadano", "puntos": 0, "barrio": "Oriente", "centro_id": None},
    {"id": 7, "nombre": "Sofía Herrera", "correo": "sofia@correo.com", "password": "sofia123",
     "rol": "ciudadano", "puntos": 0, "barrio": "Poniente", "centro_id": None},
    {"id": 8, "nombre": "Diego Torres", "correo": "diego@correo.com", "password": "diego123",
     "rol": "ciudadano", "puntos": 0, "barrio": "Norte", "centro_id": None},
]

recompensas = [
    {"id": 1, "nombre": "Pase de transporte (1 día)", "descripcion": "Viajes ilimitados en transporte público por un día.",
     "costo": 150, "stock": 20, "icono": "🚌"},
    {"id": 2, "nombre": "Árbol plantado a tu nombre", "descripcion": "Plantamos un árbol nativo y te enviamos su ubicación.",
     "costo": 300, "stock": 50, "icono": "🌳"},
    {"id": 3, "nombre": "Bolsa reutilizable", "descripcion": "Bolsa de tela resistente con el logo de EcoPuntos.",
     "costo": 80, "stock": 35, "icono": "👜"},
    {"id": 4, "nombre": "Descuento 15% Café Local", "descripcion": "Cupón válido en cafeterías aliadas del barrio.",
     "costo": 120, "stock": 15, "icono": "☕"},
    {"id": 5, "nombre": "Kit de compostaje", "descripcion": "Compostera doméstica con guía de uso.",
     "costo": 600, "stock": 5, "icono": "🪴"},
    {"id": 6, "nombre": "Entrada al museo de ciencias", "descripcion": "Una entrada general para cualquier día.",
     "costo": 250, "stock": 0, "icono": "🏛️"},
]

entregas = []   # {id, usuario_id, centro_id, encargado_id, fecha, detalles: [{material_id, kilos, puntos}]}
canjes = []     # {id, usuario_id, recompensa_id, fecha, codigo}


def _generar_entregas_de_prueba():
    """Crea un historial de entregas de los últimos 6 meses."""
    rnd = random.Random(42)  # semilla fija: siempre los mismos datos
    hoy = datetime.now()
    ciudadanos = [u for u in usuarios if u["rol"] == "ciudadano"]
    for _ in range(70):
        usuario = rnd.choice(ciudadanos)
        centro = rnd.choice(centros)
        fecha = hoy - timedelta(days=rnd.randint(0, 180), hours=rnd.randint(0, 10))
        detalles = []
        for material_id in rnd.sample(centro["materiales"], k=rnd.randint(1, min(3, len(centro["materiales"])))):
            kilos = round(rnd.uniform(0.5, 6.0), 1)
            detalles.append({"material_id": material_id, "kilos": kilos,
                             "puntos": calcular_puntos(material_id, kilos)})
        _guardar_entrega(usuario["id"], centro["id"], 2, detalles, fecha)
    entregas.sort(key=lambda e: e["fecha"])


# ---------------------------------------------------------------------------
# Consultas
# ---------------------------------------------------------------------------

def obtener_usuario(usuario_id):
    return next((u for u in usuarios if u["id"] == usuario_id), None)


def obtener_usuario_por_correo(correo):
    correo = correo.strip().lower()
    return next((u for u in usuarios if u["correo"] == correo), None)


def obtener_material(material_id):
    return next((m for m in materiales if m["id"] == material_id), None)


def obtener_centro(centro_id):
    return next((c for c in centros if c["id"] == centro_id), None)


def listar_ciudadanos():
    return [u for u in usuarios if u["rol"] == "ciudadano"]


def calcular_puntos(material_id, kilos):
    """Equivale a la función fn_calcular_puntos de la base de datos."""
    return round(obtener_material(material_id)["puntos_por_kg"] * kilos)


def _co2_de(detalles):
    return sum(d["kilos"] * obtener_material(d["material_id"])["co2_por_kg"] for d in detalles)


def entregas_de_usuario(usuario_id):
    resultado = []
    for e in reversed(entregas):
        if e["usuario_id"] == usuario_id:
            resultado.append(_entrega_con_detalle(e))
    return resultado


def ultimas_entregas(cantidad=10):
    return [_entrega_con_detalle(e) for e in list(reversed(entregas))[:cantidad]]


def _entrega_con_detalle(e):
    return {
        **e,
        "usuario": obtener_usuario(e["usuario_id"]),
        "centro": obtener_centro(e["centro_id"]),
        "kilos": round(sum(d["kilos"] for d in e["detalles"]), 1),
        "puntos": sum(d["puntos"] for d in e["detalles"]),
        "materiales": [obtener_material(d["material_id"]) for d in e["detalles"]],
    }


def canjes_de_usuario(usuario_id):
    return [{**c, "recompensa": next(r for r in recompensas if r["id"] == c["recompensa_id"])}
            for c in reversed(canjes) if c["usuario_id"] == usuario_id]


def resumen_usuario(usuario_id):
    detalles = [d for e in entregas if e["usuario_id"] == usuario_id for d in e["detalles"]]
    return {
        "entregas": sum(1 for e in entregas if e["usuario_id"] == usuario_id),
        "kilos": round(sum(d["kilos"] for d in detalles), 1),
        "co2": round(_co2_de(detalles), 1),
        "participantes": len(listar_ciudadanos()),
        "posicion": next((i + 1 for i, fila in enumerate(ranking()) if fila["usuario"]["id"] == usuario_id), None),
    }


def kilos_por_material(usuario_id=None):
    """Composición de lo reciclado: kilos y porcentaje por material."""
    detalles = [d for e in entregas if not usuario_id or e["usuario_id"] == usuario_id for d in e["detalles"]]
    total = sum(d["kilos"] for d in detalles) or 1
    filas = []
    for m in materiales:
        kilos = sum(d["kilos"] for d in detalles if d["material_id"] == m["id"])
        filas.append({"material": m, "kilos": round(kilos, 1), "porcentaje": round(kilos / total * 100, 1)})
    return sorted(filas, key=lambda f: f["kilos"], reverse=True)


def material_principal(usuario_id=None):
    """El material con más kilos: su foto es el fondo de la pantalla."""
    composicion = kilos_por_material(usuario_id)
    return composicion[0]["material"] if composicion[0]["kilos"] > 0 else obtener_material(2)


def material_principal_reciente(cantidad=20):
    """El material con más kilos en las últimas entregas registradas."""
    kilos = {}
    for e in entregas[-cantidad:]:
        for d in e["detalles"]:
            kilos[d["material_id"]] = kilos.get(d["material_id"], 0) + d["kilos"]
    return obtener_material(max(kilos, key=kilos.get)) if kilos else obtener_material(2)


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
    nombres_mes = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    series = {m["id"]: [0.0] * meses for m in materiales}
    for e in entregas:
        if usuario_id and e["usuario_id"] != usuario_id:
            continue
        clave = (e["fecha"].year, e["fecha"].month)
        if clave in claves:
            for d in e["detalles"]:
                series[d["material_id"]][claves.index(clave)] += d["kilos"]
    return {
        "etiquetas": [nombres_mes[m - 1] for _, m in claves],
        "series": [{"nombre": m["nombre"], "color": m["color"],
                    "datos": [round(v, 1) for v in series[m["id"]]]} for m in materiales],
    }


def ranking():
    """Equivale a la vista vw_ranking."""
    filas = []
    for u in listar_ciudadanos():
        detalles = [d for e in entregas if e["usuario_id"] == u["id"] for d in e["detalles"]]
        filas.append({
            "usuario": u,
            "kilos": round(sum(d["kilos"] for d in detalles), 1),
            "puntos_ganados": sum(d["puntos"] for d in detalles),
            "co2": round(_co2_de(detalles), 1),
        })
    return sorted(filas, key=lambda f: f["kilos"], reverse=True)


def estadisticas_generales():
    detalles = [d for e in entregas for d in e["detalles"]]
    return {
        "usuarios": len(listar_ciudadanos()),
        "centros": len(centros),
        "entregas": len(entregas),
        "kilos": round(sum(d["kilos"] for d in detalles), 1),
        "co2": round(_co2_de(detalles), 1),
        "canjes": len(canjes),
        "por_material": kilos_por_material(),
    }


# ---------------------------------------------------------------------------
# Operaciones (en la base de datos real serán transacciones)
# ---------------------------------------------------------------------------

def _guardar_entrega(usuario_id, centro_id, encargado_id, detalles, fecha=None):
    entrega = {"id": len(entregas) + 1, "usuario_id": usuario_id, "centro_id": centro_id,
               "encargado_id": encargado_id, "fecha": fecha or datetime.now(), "detalles": detalles}
    entregas.append(entrega)
    obtener_usuario(usuario_id)["puntos"] += sum(d["puntos"] for d in detalles)
    return entrega


def registrar_entrega(usuario_id, centro_id, encargado_id, lineas):
    """
    Simula sp_registrar_entrega.
    lineas: lista de (material_id, kilos).
    Devuelve (ok, mensaje). Si algo falla no se guarda nada (como un ROLLBACK).
    """
    usuario = obtener_usuario(usuario_id)
    centro = obtener_centro(centro_id)
    if not usuario or usuario["rol"] != "ciudadano":
        return False, "No hay ningún ciudadano con ese correo. Elígelo de la lista o pídele que lo confirme."
    if not centro:
        return False, "El centro no existe."
    if not lineas:
        return False, "Agrega al menos un material con sus kilos."

    detalles = []
    for material_id, kilos in lineas:
        if material_id not in centro["materiales"]:
            return False, f"{centro['nombre']} no acepta {obtener_material(material_id)['nombre']}."
        if kilos <= 0:
            return False, "Los kilos deben ser mayores a 0."
        detalles.append({"material_id": material_id, "kilos": kilos,
                         "puntos": calcular_puntos(material_id, kilos)})

    entrega = _guardar_entrega(usuario_id, centro_id, encargado_id, detalles)
    puntos = sum(d["puntos"] for d in entrega["detalles"])
    return True, f"Entrega registrada: {usuario['nombre']} ganó {puntos} puntos."


def canjear_recompensa(usuario_id, recompensa_id):
    """
    Simula sp_canjear_recompensa: valida puntos y stock, descuenta ambos
    y guarda el canje. Si una validación falla no se modifica nada.
    """
    usuario = obtener_usuario(usuario_id)
    recompensa = next((r for r in recompensas if r["id"] == recompensa_id), None)
    if not recompensa:
        return False, "La recompensa no existe."
    if recompensa["stock"] <= 0:
        return False, "Esta recompensa está agotada."
    if usuario["puntos"] < recompensa["costo"]:
        faltan = recompensa["costo"] - usuario["puntos"]
        return False, f"Te faltan {faltan} puntos para canjear esta recompensa."

    usuario["puntos"] -= recompensa["costo"]
    recompensa["stock"] -= 1
    codigo = f"ECO-{random.randint(100000, 999999)}"
    canjes.append({"id": len(canjes) + 1, "usuario_id": usuario_id, "recompensa_id": recompensa_id,
                   "fecha": datetime.now(), "codigo": codigo})
    return True, f"¡Canje exitoso! Tu código es {codigo}."


_generar_entregas_de_prueba()
