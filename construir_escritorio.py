"""Genera dist/EcoPuntos.exe. Uso: python construir_escritorio.py [carpeta de salida]"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

raiz = Path(__file__).parent
# Carpeta corta: PyInstaller falla con rutas de trabajo muy largas en Windows
salida = Path(sys.argv[1]) if len(sys.argv) > 1 else raiz / "dist"  # otra carpeta si el .exe anterior sigue abierto
trabajo = Path(tempfile.gettempdir()) / "ecopuntos-build"
shutil.rmtree(trabajo, ignore_errors=True)
trabajo.mkdir(parents=True)

icono = trabajo / "EcoPuntos.ico"
Image.open(raiz / "static/iconos/icono-512.png").save(icono, sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])

subprocess.run([
    sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed",
    "--name", "EcoPuntos",
    "--icon", str(icono),
    "--add-data", f"{raiz / 'templates'};templates",
    "--add-data", f"{raiz / 'static'};static",
    "--collect-all", "webview",
    "--distpath", str(salida),
    "--workpath", str(trabajo / "build"),
    "--specpath", str(trabajo),
    str(raiz / "escritorio.py"),
], check=True, cwd=raiz)
print("Listo:", salida / "EcoPuntos.exe")
