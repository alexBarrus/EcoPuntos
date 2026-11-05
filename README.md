# EcoPuntos ♻️

Sistema de reciclaje con recompensas para una cooperativa municipal de centros de acopio.
Proyecto alineado con los ODS 11 (Ciudades sostenibles), 12 (Producción y consumo responsables)
y 13 (Acción climática).

## Requisitos

- Python 3.14 o superior
- MariaDB 11.8 o superior (se usará cuando la base de datos esté lista)

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python app.py
```

Abre <http://localhost:5000> en el navegador.
Desde un celular en la misma red Wi-Fi: `http://IP-DE-LA-PC:5000`.

> La interfaz carga Tailwind, Chart.js y Leaflet desde internet, así que necesita conexión.

## Cuentas de prueba

| Rol | Correo | Contraseña |
|---|---|---|
| Ciudadano | ana@correo.com | ana123 |
| Encargado de centro | encargado@ecopuntos.org | encargado123 |
| Administrador | admin@ecopuntos.org | admin123 |

## Estructura

```
app.py            Rutas de Flask y control de permisos por rol
repositorio.py    Acceso a datos (por ahora datos de prueba en memoria)
templates/        Pantallas HTML (Jinja2 + Tailwind)
static/           CSS y JavaScript propios
```

Por ahora los datos viven en memoria y se reinician al cerrar la aplicación.
Cuando la base de datos esté lista, solo se modifica `repositorio.py` para usar PyMySQL.
