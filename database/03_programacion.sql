-- EcoPuntos: función, vista y procedimientos almacenados
-- Ejecutar después de 01_esquema.sql. Se puede repetir sin perder datos: solo reemplaza estos objetos.

SET NAMES utf8mb4;
USE ecopuntos;

-- Función: recibe un material y sus kilos, y devuelve los puntos que valen.
CREATE OR REPLACE FUNCTION fn_calcular_puntos(p_id_material INT, p_kilos DECIMAL(8,2))
RETURNS INT
READS SQL DATA
RETURN (SELECT ROUND(puntos_por_kg * p_kilos) FROM materiales WHERE id_material = p_id_material);

-- Vista: una consulta guardada con nombre. Se usa como si fuera una tabla.
-- Solo incluye columnas públicas: ni el correo ni la contraseña forman parte de ella.
CREATE OR REPLACE VIEW vw_ranking AS
SELECT u.id_usuario, u.nombre, u.puntos, u.barrio,
       COALESCE(t.kilos, 0) AS kilos,
       COALESCE(t.puntos_ganados, 0) AS puntos_ganados,
       COALESCE(t.co2, 0) AS co2
FROM usuarios u
LEFT JOIN (
    SELECT e.id_ciudadano,
           SUM(d.kilos) AS kilos,
           SUM(d.puntos) AS puntos_ganados,
           SUM(d.kilos * m.co2_por_kg) AS co2
    FROM entregas e
    JOIN detalle_entrega d ON d.id_entrega = e.id_entrega
    JOIN materiales m ON m.id_material = d.id_material
    GROUP BY e.id_ciudadano
) t ON t.id_ciudadano = u.id_usuario
WHERE u.rol = 'ciudadano';

DELIMITER $$

-- Crea una cuenta. El rol y los puntos están fijos aquí, para que nadie pueda elegirlos.
CREATE OR REPLACE PROCEDURE sp_registrar_ciudadano(
    IN p_nombre        VARCHAR(100),
    IN p_correo        VARCHAR(150),
    IN p_password_hash VARCHAR(255),
    IN p_barrio        VARCHAR(80)
)
MODIFIES SQL DATA
BEGIN
    INSERT INTO usuarios (nombre, correo, password_hash, rol, puntos, barrio)
    VALUES (p_nombre, p_correo, p_password_hash, 'ciudadano', 0, p_barrio);
    COMMIT;
END$$

-- Registra una entrega completa, o nada si alguna regla no se cumple.
-- p_lineas es un JSON: [{"material": 1, "kilos": 2.5}, {"material": 4, "kilos": 1}]
CREATE OR REPLACE PROCEDURE sp_registrar_entrega(
    IN  p_id_ciudadano INT,
    IN  p_id_encargado INT,
    IN  p_id_centro    INT,
    IN  p_lineas       JSON,
    OUT p_puntos       INT,
    OUT p_nombre       VARCHAR(100)
)
MODIFIES SQL DATA
BEGIN
    DECLARE v_rol_ciudadano    VARCHAR(10);
    DECLARE v_rol_responsable  VARCHAR(10);
    DECLARE v_centro_encargado INT;
    DECLARE v_nombre_centro    VARCHAR(100);
    DECLARE v_material         VARCHAR(60);
    DECLARE v_mensaje          VARCHAR(128);
    DECLARE v_id_entrega       INT;

    -- Si cualquier instrucción falla: deshace todo y le entrega el error a quien llamó.
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET @bitacora_origen = NULL, @bitacora_responsable = NULL;
        RESIGNAL;
    END;

    -- Convierte el JSON en una tabla temporal para poder revisarlo con SQL.
    DROP TEMPORARY TABLE IF EXISTS tmp_lineas;
    CREATE TEMPORARY TABLE tmp_lineas AS
        SELECT l.id_material, l.kilos
        FROM JSON_TABLE(p_lineas, '$[*]' COLUMNS (
            id_material INT           PATH '$.material',
            kilos       DECIMAL(8,2)  PATH '$.kilos'
        )) AS l;

    START TRANSACTION;

    -- FOR UPDATE bloquea al ciudadano hasta el COMMIT, para que dos operaciones no se pisen.
    SELECT rol, nombre INTO v_rol_ciudadano, p_nombre
    FROM usuarios WHERE id_usuario = p_id_ciudadano FOR UPDATE;
    IF v_rol_ciudadano IS NULL OR v_rol_ciudadano <> 'ciudadano' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'No hay ningún ciudadano con ese correo. Elígelo de la lista o pídele que lo confirme.';
    END IF;

    SELECT rol, id_centro INTO v_rol_responsable, v_centro_encargado
    FROM usuarios WHERE id_usuario = p_id_encargado;
    IF v_rol_responsable IS NULL OR v_rol_responsable = 'ciudadano' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El responsable de la entrega no es válido.';
    END IF;
    IF v_rol_responsable = 'encargado' AND NOT (v_centro_encargado <=> p_id_centro) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El encargado solo puede registrar entregas en su centro.';
    END IF;

    SELECT nombre INTO v_nombre_centro FROM centros WHERE id_centro = p_id_centro;
    IF v_nombre_centro IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El centro no existe.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM tmp_lineas) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Agrega al menos un material con sus kilos.';
    END IF;
    IF EXISTS (SELECT 1 FROM tmp_lineas WHERE kilos IS NULL OR kilos < 0.1 OR kilos > 100) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Los kilos de cada material deben estar entre 0.1 y 100.';
    END IF;
    IF EXISTS (SELECT 1 FROM tmp_lineas l
               LEFT JOIN materiales m ON m.id_material = l.id_material
               WHERE m.id_material IS NULL) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Uno de los materiales no existe.';
    END IF;

    SELECT m.nombre INTO v_material
    FROM tmp_lineas l
    JOIN materiales m ON m.id_material = l.id_material
    LEFT JOIN centro_material cm ON cm.id_material = l.id_material AND cm.id_centro = p_id_centro
    WHERE cm.id_centro IS NULL
    LIMIT 1;
    IF v_material IS NOT NULL THEN
        SET v_mensaje = LEFT(CONCAT(v_nombre_centro, ' no acepta ', v_material, '.'), 128);
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_mensaje;
    END IF;

    INSERT INTO entregas (id_ciudadano, id_encargado, id_centro)
    VALUES (p_id_ciudadano, p_id_encargado, p_id_centro);
    SET v_id_entrega = LAST_INSERT_ID();

    INSERT INTO detalle_entrega (id_entrega, id_material, kilos, puntos)
    SELECT v_id_entrega, id_material, kilos, fn_calcular_puntos(id_material, kilos)
    FROM tmp_lineas;

    SELECT SUM(puntos) INTO p_puntos FROM detalle_entrega WHERE id_entrega = v_id_entrega;

    -- Estas variables le dicen al trigger de la bitácora de dónde viene el cambio.
    SET @bitacora_origen = 'entrega', @bitacora_responsable = p_id_encargado;
    UPDATE usuarios SET puntos = puntos + p_puntos WHERE id_usuario = p_id_ciudadano;
    SET @bitacora_origen = NULL, @bitacora_responsable = NULL;

    COMMIT;
    DROP TEMPORARY TABLE IF EXISTS tmp_lineas;
END$$

-- Canjea una recompensa: valida puntos y stock, descuenta ambos y guarda el canje.
CREATE OR REPLACE PROCEDURE sp_canjear_recompensa(
    IN p_id_ciudadano  INT,
    IN p_id_recompensa INT,
    IN p_codigo        VARCHAR(20)
)
MODIFIES SQL DATA
BEGIN
    DECLARE v_costo   INT;
    DECLARE v_stock   INT;
    DECLARE v_puntos  INT;
    DECLARE v_rol     VARCHAR(10);
    DECLARE v_mensaje VARCHAR(128);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET @bitacora_origen = NULL, @bitacora_responsable = NULL;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT costo, stock INTO v_costo, v_stock
    FROM recompensas WHERE id_recompensa = p_id_recompensa FOR UPDATE;
    IF v_costo IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La recompensa no existe.';
    END IF;
    IF v_stock <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Esta recompensa está agotada.';
    END IF;

    SELECT puntos, rol INTO v_puntos, v_rol
    FROM usuarios WHERE id_usuario = p_id_ciudadano FOR UPDATE;
    IF v_rol IS NULL OR v_rol <> 'ciudadano' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Solo un ciudadano puede canjear recompensas.';
    END IF;
    IF v_puntos < v_costo THEN
        SET v_mensaje = CONCAT('Te faltan ', v_costo - v_puntos, ' puntos para canjear esta recompensa.');
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_mensaje;
    END IF;

    UPDATE recompensas SET stock = stock - 1 WHERE id_recompensa = p_id_recompensa;

    SET @bitacora_origen = 'canje', @bitacora_responsable = p_id_ciudadano;
    UPDATE usuarios SET puntos = puntos - v_costo WHERE id_usuario = p_id_ciudadano;
    SET @bitacora_origen = NULL, @bitacora_responsable = NULL;

    INSERT INTO canjes (id_ciudadano, id_recompensa, codigo, puntos_gastados)
    VALUES (p_id_ciudadano, p_id_recompensa, p_codigo, v_costo);

    COMMIT;
END$$

DELIMITER ;
