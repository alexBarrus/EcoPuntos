"""
EcoPuntos como aplicación de escritorio.

Arranca el servidor de Flask dentro del mismo programa, solo accesible desde
este equipo, y lo muestra en una ventana propia. No abre ningún navegador.
"""

import os
import threading
from pathlib import Path

import webview
from werkzeug.serving import make_server

os.environ["ECOPUNTOS_ESCRITORIO"] = "1"

from app import app  # noqa: E402  (la variable de entorno debe existir antes)

# Puerto fijo para que el tema y la opción de fotos se recuerden entre usos.
PUERTO_PREFERIDO = 57831


def crear_servidor():
    try:
        return make_server("127.0.0.1", PUERTO_PREFERIDO, app, threaded=True)
    except OSError:
        return make_server("127.0.0.1", 0, app, threaded=True)


def main():
    servidor = crear_servidor()
    threading.Thread(target=servidor.serve_forever, daemon=True).start()

    datos = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "EcoPuntos"
    webview.create_window(
        "EcoPuntos",
        f"http://127.0.0.1:{servidor.server_port}/",
        width=1280,
        height=820,
        min_size=(400, 600),
    )
    webview.start(gui="edgechromium", private_mode=False, storage_path=str(datos))
    servidor.shutdown()


if __name__ == "__main__":
    main()
