-- EcoPuntos: usuarios de MariaDB y sus permisos
-- Ejecutar como root, después de 03_programacion.sql, dentro del cliente de MariaDB:
--
--   SET @clave_app = 'contraseña1', @clave_consulta = 'contraseña2', @clave_admin = 'contraseña3';
--   SOURCE database/04_usuarios.sql
--
-- Las contraseñas no se escriben aquí porque este archivo se sube a GitHub.
-- Si falta alguna, MariaDB marca un error de sintaxis al crear ese usuario.

USE ecopuntos;

-- CREATE USER solo acepta la contraseña como texto fijo, no como variable.
-- Por eso se arma la instrucción completa y se ejecuta con PREPARE.
SET @sql = CONCAT("CREATE OR REPLACE USER 'ecopuntos_app'@'localhost' IDENTIFIED BY ", QUOTE(@clave_app));
PREPARE crear FROM @sql;
EXECUTE crear;
DEALLOCATE PREPARE crear;

SET @sql = CONCAT("CREATE OR REPLACE USER 'ecopuntos_consulta'@'localhost' IDENTIFIED BY ", QUOTE(@clave_consulta));
PREPARE crear FROM @sql;
EXECUTE crear;
DEALLOCATE PREPARE crear;

SET @sql = CONCAT("CREATE OR REPLACE USER 'ecopuntos_admin'@'localhost' IDENTIFIED BY ", QUOTE(@clave_admin));
PREPARE crear FROM @sql;
EXECUTE crear;
DEALLOCATE PREPARE crear;

-- La aplicación: puede leer lo que muestran las pantallas y llamar a los procedimientos.
-- No tiene INSERT, UPDATE ni DELETE: todo cambio pasa por las reglas de los procedimientos,
-- que se ejecutan con los permisos de quien los creó. No puede ver la bitácora.
GRANT SELECT ON ecopuntos.usuarios        TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.centros         TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.materiales      TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.centro_material TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.entregas        TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.detalle_entrega TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.recompensas     TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.canjes          TO 'ecopuntos_app'@'localhost';
GRANT SELECT ON ecopuntos.vw_ranking      TO 'ecopuntos_app'@'localhost';
GRANT EXECUTE ON ecopuntos.*              TO 'ecopuntos_app'@'localhost';

-- Reportes: solo información pública. No puede ver cuentas, contraseñas ni entregas individuales.
GRANT SELECT ON ecopuntos.vw_ranking      TO 'ecopuntos_consulta'@'localhost';
GRANT SELECT ON ecopuntos.centros         TO 'ecopuntos_consulta'@'localhost';
GRANT SELECT ON ecopuntos.materiales      TO 'ecopuntos_consulta'@'localhost';
GRANT SELECT ON ecopuntos.centro_material TO 'ecopuntos_consulta'@'localhost';
GRANT SELECT ON ecopuntos.recompensas     TO 'ecopuntos_consulta'@'localhost';

-- Administración de esta base: control total sobre ecopuntos, pero no sobre el servidor ni otras bases.
GRANT ALL PRIVILEGES ON ecopuntos.* TO 'ecopuntos_admin'@'localhost';

-- Se borran las contraseñas de la memoria de esta sesión.
SET @clave_app = NULL, @clave_consulta = NULL, @clave_admin = NULL, @sql = NULL;

SELECT user AS usuario, host AS desde FROM mysql.user WHERE user LIKE 'ecopuntos%' ORDER BY user;
