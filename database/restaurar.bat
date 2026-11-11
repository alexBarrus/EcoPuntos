@echo off
rem Reemplaza la base ecopuntos por el contenido de un respaldo.
rem Uso: database\restaurar.bat respaldos\ecopuntos_FECHA.sql
setlocal

if "%~1"=="" (
    echo Uso: database\restaurar.bat respaldos\ecopuntos_FECHA.sql
    exit /b 1
)
if not exist "%~1" (
    echo No existe el archivo "%~1".
    exit /b 1
)

for /d %%D in ("%ProgramFiles%\MariaDB *") do set "MARIADB=%%D\bin"
if not exist "%MARIADB%\mariadb.exe" (
    echo No encontre MariaDB en "%ProgramFiles%".
    exit /b 1
)
if not defined EP_ACCESO set "EP_ACCESO=-u root -p"

echo ATENCION: esto borra la base ecopuntos actual y la reemplaza por "%~1".
set /p "CONFIRMA=Escribe SI para continuar: "
if /i not "%CONFIRMA%"=="SI" (
    echo Cancelado. No se cambio nada.
    exit /b 1
)

"%MARIADB%\mariadb.exe" %EP_ACCESO% --default-character-set=utf8mb4 < "%~1"
if errorlevel 1 (
    echo La restauracion fallo.
    exit /b 1
)

echo Base restaurada desde "%~1".
