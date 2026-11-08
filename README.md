# EcoPuntos ♻️

Sistema de reciclaje con recompensas para una cooperativa municipal de centros de acopio.
Proyecto alineado con los ODS 11 (Ciudades sostenibles), 12 (Producción y consumo responsables)
y 13 (Acción climática).

## Requisitos

- Windows 10 u 11
- Python 3.14 (probado con esta versión). Al instalarlo, marca **Add python.exe to PATH**
- Git
- Conexión a internet: la interfaz carga estilos, fuentes, mapa y fotos desde la red
- Acceso al repositorio, si es privado: el dueño te agrega en **Settings → Collaborators**
- MariaDB 11.8 o superior (se usará cuando la base de datos esté lista)

## Guía paso a paso

Todos los comandos se escriben en el **Símbolo del sistema**. Para abrirlo, presiona
**Windows + R**, escribe `cmd` y pulsa **Enter**.

### 1. Descargar el proyecto (solo la primera vez)

Se guarda en tu carpeta de usuario porque Windows da errores con rutas muy largas.

```bat
cd %USERPROFILE%
git clone https://github.com/alexBarrus/EcoPuntos.git
cd EcoPuntos
```

### 2. Preparar el entorno (solo la primera vez)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Sabrás que el entorno está activo porque la línea empieza con `(.venv)`.

### 3. Abrir la aplicación en el navegador

Cada vez que vuelvas a abrir el Símbolo del sistema, entra primero al proyecto:

```bat
cd %USERPROFILE%\EcoPuntos
.venv\Scripts\activate
python app.py
```

Abre <http://localhost:5000> en Chrome o Edge y entra con una de las
[cuentas de prueba](#cuentas-de-prueba). Para apagarla, presiona **Ctrl + C** en esa ventana.

Desde un celular conectado al mismo Wi-Fi: `http://IP-DE-LA-PC:5000`. La IP se ve con el
comando `ipconfig`, en la línea **Dirección IPv4**.

### 4. Crear el programa `EcoPuntos.exe`

No hace falta tener encendida la aplicación del paso 3.

```bat
cd %USERPROFILE%\EcoPuntos
.venv\Scripts\activate
python construir_escritorio.py
```

Tarda uno o dos minutos. Al terminar dice `Listo:` y el archivo queda en
`dist\EcoPuntos.exe`. El `.exe` no se sube a GitHub: cada quien lo genera con este paso.

### 5. Abrir el programa

1. Entra a la carpeta `dist` del proyecto y dale doble clic a `EcoPuntos.exe`.
   Puedes copiarlo al Escritorio o a otra computadora con Windows; no necesita Python.
2. Si aparece **Windows protegió su PC**, pulsa **Más información → Ejecutar de todas formas**.
   Aparece porque el programa no tiene firma digital.
3. Se abre en su propia ventana, sin navegador.

### 6. Actualizar el proyecto cuando haya cambios

```bat
cd %USERPROFILE%\EcoPuntos
.venv\Scripts\activate
git pull
pip install -r requirements.txt
python construir_escritorio.py
```

Cierra `EcoPuntos.exe` antes de generarlo otra vez.

### Si algo sale mal

| Problema | Solución |
|---|---|
| `python` no se reconoce | Reinstala Python marcando **Add python.exe to PATH** |
| `git` no se reconoce | Instala Git desde <https://git-scm.com> y abre otra ventana |
| `git clone` pide permiso o no encuentra el repositorio | Pide acceso al dueño e inicia sesión en GitHub cuando te lo solicite |
| `pip install` falla compilando un paquete | Usa Python 3.14: las versiones más nuevas pueden no tener esos paquetes listos |
| `El nombre del archivo o la extensión es demasiado largo` | Mueve el proyecto a `%USERPROFILE%\EcoPuntos`, borra `.venv` y repite el paso 2 |
| `Acceso denegado` al crear el `.exe` | Cierra `EcoPuntos.exe` e inténtalo de nuevo |
| La página se ve sin estilos o sin fotos | Revisa la conexión a internet |
| El navegador muestra una versión vieja | Pulsa **Ctrl + F5** dos veces |

## Cuentas de prueba

| Rol | Correo | Contraseña |
|---|---|---|
| Ciudadano | ana@correo.com | ana123 |
| Encargado de centro | encargado@ecopuntos.org | encargado123 |
| Administrador | admin@ecopuntos.org | admin123 |

## Estructura

```
app.py                    Rutas de Flask y control de permisos por rol
repositorio.py            Acceso a datos (por ahora datos de prueba en memoria)
escritorio.py             Abre la aplicación en su propia ventana
construir_escritorio.py   Genera dist\EcoPuntos.exe
templates/                Pantallas HTML (Jinja2 + Tailwind)
static/                   CSS, JavaScript, íconos y archivos de la app instalable
```

Por ahora los datos viven en memoria y se reinician al cerrar la aplicación.
Cuando la base de datos esté lista, solo se modifica `repositorio.py` para usar PyMySQL.
