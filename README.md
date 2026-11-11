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
- MariaDB 11.8 o superior, encendido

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

### 3. Crear la base de datos (solo la primera vez)

**Atención:** el primer script borra la base `ecopuntos` si ya existe. Si tu MariaDB es otra
versión, cambia `13.0` por la tuya. Cada comando pide tu contraseña de MariaDB.

```bat
"C:\Program Files\MariaDB 13.0\bin\mariadb.exe" -u root -p --default-character-set=utf8mb4 < database\01_esquema.sql
"C:\Program Files\MariaDB 13.0\bin\mariadb.exe" -u root -p --default-character-set=utf8mb4 < database\02_datos_prueba.sql
"C:\Program Files\MariaDB 13.0\bin\mariadb.exe" -u root -p --default-character-set=utf8mb4 < database\03_programacion.sql
"C:\Program Files\MariaDB 13.0\bin\mariadb.exe" -u root -p --default-character-set=utf8mb4 < database\05_mantenimiento.sql
```

Genera tres contraseñas para los usuarios de la base y guárdalas en un lugar seguro:

```bat
python -c "import secrets; [print(secrets.token_urlsafe(24)) for _ in range(3)]"
```

Abre MariaDB como administrador:

```bat
"C:\Program Files\MariaDB 13.0\bin\mariadb.exe" -u root -p --default-character-set=utf8mb4
```

Dentro de MariaDB, escribe estas dos líneas por separado, cambiando cada `CLAVE` por una de las contraseñas, y sal con `exit`:

```sql
SET @clave_app = 'CLAVE1', @clave_consulta = 'CLAVE2', @clave_admin = 'CLAVE3';
SOURCE database/04_usuarios.sql
```

Crea tu archivo de configuración, que nunca se sube a GitHub:

```bat
copy .env.ejemplo .env
python -c "import secrets; print(secrets.token_hex(32))"
notepad .env
```

En `DB_PASSWORD` escribe la contraseña de `ecopuntos_app` (CLAVE1) y en `SECRET_KEY` pega el texto que generó
el segundo comando. Guarda y cierra.

### 4. Abrir la aplicación en el navegador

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

### 5. Crear el programa `EcoPuntos.exe`

No hace falta tener encendida la aplicación del paso 4.

```bat
cd %USERPROFILE%\EcoPuntos
.venv\Scripts\activate
python construir_escritorio.py
```

Tarda uno o dos minutos. Al terminar dice `Listo:` y el archivo queda en
`dist\EcoPuntos.exe`. El `.exe` no se sube a GitHub: cada quien lo genera con este paso.

### 6. Abrir el programa

1. Entra a la carpeta `dist` del proyecto y dale doble clic a `EcoPuntos.exe`.
   No necesita Python, pero sí MariaDB y una copia de tu archivo `.env` en la misma carpeta que el `.exe`.
2. Si aparece **Windows protegió su PC**, pulsa **Más información → Ejecutar de todas formas**.
   Aparece porque el programa no tiene firma digital.
3. Se abre en su propia ventana, sin navegador.

### 7. Actualizar el proyecto cuando haya cambios

```bat
cd %USERPROFILE%\EcoPuntos
.venv\Scripts\activate
git pull
pip install -r requirements.txt
python construir_escritorio.py
```

Cierra `EcoPuntos.exe` antes de generarlo otra vez. Si cambió algo en la carpeta `database`,
repite los cuatro primeros comandos del paso 3; ten en cuenta que reinician los datos.
Si solo cambió `03_programacion.sql`, basta con ejecutar ese, y los datos se conservan.

### 8. Respaldar y dar mantenimiento

Cierra la aplicación antes de restaurar. Los respaldos quedan en la carpeta `respaldos`, que no se sube a
GitHub porque contiene correos y hashes de contraseñas.

```bat
database\respaldar.bat
database\restaurar.bat respaldos\ecopuntos_FECHA.sql
```

`restaurar.bat` reemplaza la base actual y pide escribir `SI` antes de hacerlo. Si restauras en otra
computadora, ejecuta después el paso de `04_usuarios.sql`, porque los usuarios no viajan en el respaldo.

Para revisar y optimizar las tablas, de vez en cuando:

```bat
"C:\Program Files\MariaDB 13.0\bin\mariadb.exe" -u root -p --default-character-set=utf8mb4 < database\05_mantenimiento.sql
```

### 9. Abrir desde otros dispositivos

La aplicación y MariaDB corren en una sola computadora; los demás entran por el navegador, sin instalar nada.

1. Usa una computadora con el proyecto listo (pasos 1 a 3). Si no es la tuya, lleva un respaldo y restáuralo.
2. Conecta esa computadora y los otros dispositivos a la misma red Wi-Fi o a un hotspot del celular.
3. Abre el Símbolo del sistema **como administrador** y permite el puerto, solo la primera vez:

   ```bat
   netsh advfirewall firewall add rule name="EcoPuntos" dir=in action=allow protocol=TCP localport=5000 profile=private
   ```

4. En Windows, deja esa red como **Privada**.
5. Ejecuta `python app.py` y busca la línea `Running on http://192.168.x.x:5000`.
6. Abre esa dirección en los otros dispositivos.

La conexión no está cifrada (`http`), así que úsala solo en una red de confianza y con contraseñas de prueba.
En otros dispositivos la app se usa desde el navegador: instalarla como app requiere `https`.

### Si algo sale mal

| Problema | Solución |
|---|---|
| `python` no se reconoce | Reinstala Python marcando **Add python.exe to PATH** |
| `git` no se reconoce | Instala Git desde <https://git-scm.com> y abre otra ventana |
| `git clone` pide permiso o no encuentra el repositorio | Pide acceso al dueño e inicia sesión en GitHub cuando te lo solicite |
| `pip install` falla compilando un paquete | Usa Python 3.14: las versiones más nuevas pueden no tener esos paquetes listos |
| `El nombre del archivo o la extensión es demasiado largo` | Mueve el proyecto a `%USERPROFILE%\EcoPuntos`, borra `.venv` y repite el paso 2 |
| `Acceso denegado` al crear el `.exe` | Cierra `EcoPuntos.exe` e inténtalo de nuevo |
| `No se pudo conectar con la base de datos` | Revisa que MariaDB esté encendido y que el archivo `.env` tenga la contraseña correcta |
| La página se ve sin estilos o sin fotos | Revisa la conexión a internet |
| El navegador muestra una versión vieja | Pulsa **Ctrl + F5** dos veces |

## Cuentas de prueba

Cualquier persona puede crear una cuenta de ciudadano con **Regístrate**, en el inicio de sesión.
Para mostrar estas cuentas en el inicio de sesión durante la presentación, pon `ECOPUNTOS_DEMO=1` en el archivo `.env`.

| Rol | Correo | Contraseña |
|---|---|---|
| Ciudadano | ana@correo.com | ana123 |
| Encargado de centro | encargado@ecopuntos.org | encargado123 |
| Administrador | admin@ecopuntos.org | admin123 |

## Estructura

```
app.py                    Rutas de Flask y control de permisos por rol
repositorio.py            Consultas y llamadas a procedimientos de MariaDB (PyMySQL)
configuracion.py          Lee los ajustes del archivo .env
database/                 Scripts SQL, respaldo y restauración
escritorio.py             Abre la aplicación en su propia ventana
construir_escritorio.py   Genera dist\EcoPuntos.exe
templates/                Pantallas HTML (Jinja2 + Tailwind)
static/                   CSS, JavaScript, íconos y archivos de la app instalable
```

Los datos viven en MariaDB y se conservan al cerrar la aplicación.
Tu contraseña va solo en `.env`, que Git ignora.
