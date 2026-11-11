-- EcoPuntos: índices y mantenimiento de la base
-- Ejecutar como root. Se puede repetir sin perder datos; conviene correrlo cada cierto tiempo.

SET NAMES utf8mb4;
USE ecopuntos;

-- Un índice funciona como el índice de un libro: evita revisar la tabla fila por fila.
-- Las llaves primarias y foráneas ya tienen el suyo; estos cubren las búsquedas por fecha.
CREATE INDEX IF NOT EXISTS idx_entregas_fecha           ON entregas (fecha);
CREATE INDEX IF NOT EXISTS idx_entregas_ciudadano_fecha ON entregas (id_ciudadano, fecha);
CREATE INDEX IF NOT EXISTS idx_canjes_ciudadano_fecha   ON canjes (id_ciudadano, fecha);
CREATE INDEX IF NOT EXISTS idx_bitacora_usuario_fecha   ON bitacora (id_usuario, fecha);

-- CHECK busca daños en las tablas. Cada fila debe decir "OK".
CHECK TABLE centros, usuarios, materiales, centro_material, entregas, detalle_entrega, recompensas, canjes, bitacora;

-- ANALYZE actualiza las estadísticas con las que MariaDB elige el camino más rápido.
ANALYZE TABLE centros, usuarios, materiales, centro_material, entregas, detalle_entrega, recompensas, canjes, bitacora;

-- OPTIMIZE reorganiza las tablas y recupera el espacio de lo que se borró.
-- En InnoDB es normal ver el aviso "doing recreate + analyze instead".
OPTIMIZE TABLE centros, usuarios, materiales, centro_material, entregas, detalle_entrega, recompensas, canjes, bitacora;
