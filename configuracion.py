"""
Ajustes de EcoPuntos. Los datos sensibles se leen del archivo .env,
que no se sube a GitHub; .env.ejemplo muestra qué debe contener.
"""

import os
import secrets
import sys
from pathlib import Path

from dotenv import load_dotenv

# En el .exe, el .env va junto al programa; al desarrollar, en la carpeta del proyecto.
CARPETA = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
load_dotenv(CARPETA / ".env")

BASE_DE_DATOS = {
    "host": os.environ.get("DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "ecopuntos_app"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "ecopuntos"),
}

# Firma las sesiones. Sin una clave fija, se crea una al azar y las sesiones duran hasta cerrar la app.
CLAVE_SECRETA = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Muestra las cuentas de prueba en el inicio de sesión. Apagado por defecto.
MODO_DEMO = os.environ.get("ECOPUNTOS_DEMO") == "1"

# La depuración enseña código al ocurrir un error: solo para desarrollar en tu propia computadora.
DEPURACION = os.environ.get("FLASK_DEBUG") == "1"
