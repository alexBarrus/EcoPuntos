@echo off
rem Crea un respaldo completo de la base en la carpeta respaldos, con la fecha en el nombre.
rem Incluye tablas, datos, procedimientos, función, vista y trigger.
setlocal

for /d %%D in ("%ProgramFiles%\MariaDB *") do set "MARIADB=%%D\bin"
if not exist "%MARIADB%\mariadb-dump.exe" (
    echo No encontre MariaDB en "%ProgramFiles%".
    exit /b 1
)

rem Se puede cambiar el acceso definiendo EP_ACCESO; por defecto entra como root y pide la contraseña.
if not defined EP_ACCESO set "EP_ACCESO=-u root -p"

cd /d "%~dp0.."
if not exist respaldos mkdir respaldos
for /f %%F in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HHmmss"') do set "FECHA=%%F"
set "ARCHIVO=respaldos\ecopuntos_%FECHA%.sql"

"%MARIADB%\mariadb-dump.exe" %EP_ACCESO% --default-character-set=utf8mb4 --single-transaction --routines --triggers --add-drop-database --databases ecopuntos --result-file="%ARCHIVO%"
if errorlevel 1 (
    echo El respaldo fallo. Revisa la contrasena y que MariaDB este encendido.
    if exist "%ARCHIVO%" del "%ARCHIVO%"
    exit /b 1
)

echo Respaldo creado: %ARCHIVO%
