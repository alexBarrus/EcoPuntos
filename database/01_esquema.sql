-- EcoPuntos: estructura de la base de datos
-- Compatible con MariaDB 11.8 o superior.
--
-- ATENCIÓN: este script borra la base "ecopuntos" si ya existe y la crea desde cero.
-- Sirve para reiniciarla mientras se desarrolla; no lo ejecutes si tiene datos que quieras conservar.

SET NAMES utf8mb4;

DROP DATABASE IF EXISTS ecopuntos;
CREATE DATABASE ecopuntos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecopuntos;

-- Las tablas se crean en este orden porque una llave foránea
-- solo puede apuntar a una tabla que ya existe.

CREATE TABLE centros (
    id_centro  INT           NOT NULL AUTO_INCREMENT,
    nombre     VARCHAR(100)  NOT NULL,
    direccion  TEXT          NOT NULL,
    latitud    DECIMAL(10,7) NOT NULL,
    longitud   DECIMAL(10,7) NOT NULL,
    horario    VARCHAR(60)   NOT NULL,
    telefono   VARCHAR(20)   NOT NULL,
    CONSTRAINT pk_centros PRIMARY KEY (id_centro),
    CONSTRAINT chk_centros_latitud  CHECK (latitud BETWEEN -90 AND 90),
    CONSTRAINT chk_centros_longitud CHECK (longitud BETWEEN -180 AND 180)
) ENGINE = InnoDB;

CREATE TABLE usuarios (
    id_usuario    INT          NOT NULL AUTO_INCREMENT,
    nombre        VARCHAR(100) NOT NULL,
    correo        VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol           ENUM('ciudadano', 'encargado', 'admin') NOT NULL DEFAULT 'ciudadano',
    puntos        INT          NOT NULL DEFAULT 0,
    barrio        VARCHAR(80)  NULL,
    id_centro     INT          NULL,
    CONSTRAINT pk_usuarios PRIMARY KEY (id_usuario),
    CONSTRAINT uq_usuarios_correo UNIQUE (correo),
    CONSTRAINT chk_usuarios_puntos CHECK (puntos >= 0),
    CONSTRAINT chk_usuarios_centro CHECK (rol = 'encargado' OR id_centro IS NULL),
    CONSTRAINT fk_usuarios_centro FOREIGN KEY (id_centro) REFERENCES centros (id_centro)
) ENGINE = InnoDB;

CREATE TABLE materiales (
    id_material   INT          NOT NULL AUTO_INCREMENT,
    nombre        VARCHAR(60)  NOT NULL,
    puntos_por_kg DECIMAL(6,2) NOT NULL,
    co2_por_kg    DECIMAL(6,2) NOT NULL,
    color         VARCHAR(7)   NOT NULL,
    icono         VARCHAR(16)  NOT NULL,
    foto          VARCHAR(100) NOT NULL,
    autor_foto    VARCHAR(100) NOT NULL,
    CONSTRAINT pk_materiales PRIMARY KEY (id_material),
    CONSTRAINT uq_materiales_nombre UNIQUE (nombre),
    CONSTRAINT chk_materiales_puntos CHECK (puntos_por_kg > 0),
    CONSTRAINT chk_materiales_co2    CHECK (co2_por_kg >= 0)
) ENGINE = InnoDB;

-- Tabla puente: qué materiales acepta cada centro.
CREATE TABLE centro_material (
    id_centro   INT NOT NULL,
    id_material INT NOT NULL,
    CONSTRAINT pk_centro_material PRIMARY KEY (id_centro, id_material),
    CONSTRAINT fk_cm_centro   FOREIGN KEY (id_centro)   REFERENCES centros (id_centro) ON DELETE CASCADE,
    CONSTRAINT fk_cm_material FOREIGN KEY (id_material) REFERENCES materiales (id_material) ON DELETE CASCADE
) ENGINE = InnoDB;

-- Encabezado de cada visita al centro. Tiene dos llaves hacia usuarios:
-- el ciudadano que entrega y el encargado que registra.
CREATE TABLE entregas (
    id_entrega   INT      NOT NULL AUTO_INCREMENT,
    id_ciudadano INT      NOT NULL,
    id_encargado INT      NOT NULL,
    id_centro    INT      NOT NULL,
    fecha        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_entregas PRIMARY KEY (id_entrega),
    CONSTRAINT fk_entregas_ciudadano FOREIGN KEY (id_ciudadano) REFERENCES usuarios (id_usuario),
    CONSTRAINT fk_entregas_encargado FOREIGN KEY (id_encargado) REFERENCES usuarios (id_usuario),
    CONSTRAINT fk_entregas_centro    FOREIGN KEY (id_centro)    REFERENCES centros (id_centro)
) ENGINE = InnoDB;

-- Una fila por cada material de la entrega.
-- Los puntos se guardan porque puntos_por_kg puede cambiar con el tiempo.
CREATE TABLE detalle_entrega (
    id_entrega  INT          NOT NULL,
    id_material INT          NOT NULL,
    kilos       DECIMAL(8,2) NOT NULL,
    puntos      INT          NOT NULL,
    CONSTRAINT pk_detalle_entrega PRIMARY KEY (id_entrega, id_material),
    CONSTRAINT chk_detalle_kilos  CHECK (kilos > 0 AND kilos <= 100),
    CONSTRAINT chk_detalle_puntos CHECK (puntos >= 0),
    CONSTRAINT fk_detalle_entrega  FOREIGN KEY (id_entrega)  REFERENCES entregas (id_entrega) ON DELETE CASCADE,
    CONSTRAINT fk_detalle_material FOREIGN KEY (id_material) REFERENCES materiales (id_material)
) ENGINE = InnoDB;

CREATE TABLE recompensas (
    id_recompensa INT          NOT NULL AUTO_INCREMENT,
    nombre        VARCHAR(100) NOT NULL,
    descripcion   TEXT         NOT NULL,
    costo         INT          NOT NULL,
    stock         INT          NOT NULL DEFAULT 0,
    icono         VARCHAR(16)  NOT NULL,
    CONSTRAINT pk_recompensas PRIMARY KEY (id_recompensa),
    CONSTRAINT chk_recompensas_costo CHECK (costo > 0),
    CONSTRAINT chk_recompensas_stock CHECK (stock >= 0)
) ENGINE = InnoDB;

-- puntos_gastados guarda el costo del momento, porque el costo de la recompensa puede cambiar.
CREATE TABLE canjes (
    id_canje        INT         NOT NULL AUTO_INCREMENT,
    id_ciudadano    INT         NOT NULL,
    id_recompensa   INT         NOT NULL,
    fecha           DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    codigo          VARCHAR(20) NOT NULL,
    puntos_gastados INT         NOT NULL,
    CONSTRAINT pk_canjes PRIMARY KEY (id_canje),
    CONSTRAINT uq_canjes_codigo UNIQUE (codigo),
    CONSTRAINT chk_canjes_puntos CHECK (puntos_gastados >= 0),
    CONSTRAINT fk_canjes_ciudadano  FOREIGN KEY (id_ciudadano)  REFERENCES usuarios (id_usuario),
    CONSTRAINT fk_canjes_recompensa FOREIGN KEY (id_recompensa) REFERENCES recompensas (id_recompensa)
) ENGINE = InnoDB;

-- Historial de cada cambio en los puntos. La llena el trigger de abajo.
-- id_responsable queda vacío cuando el cambio no se hizo desde la app.
CREATE TABLE bitacora (
    id_bitacora    INT          NOT NULL AUTO_INCREMENT,
    id_usuario     INT          NOT NULL,
    puntos_antes   INT          NOT NULL,
    puntos_despues INT          NOT NULL,
    origen         ENUM('entrega', 'canje', 'manual') NOT NULL DEFAULT 'manual',
    id_responsable INT          NULL,
    usuario_bd     VARCHAR(150) NOT NULL,
    fecha          DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_bitacora PRIMARY KEY (id_bitacora),
    CONSTRAINT fk_bitacora_usuario     FOREIGN KEY (id_usuario)     REFERENCES usuarios (id_usuario),
    CONSTRAINT fk_bitacora_responsable FOREIGN KEY (id_responsable) REFERENCES usuarios (id_usuario)
) ENGINE = InnoDB;

-- DELIMITER cambia el fin de instrucción a $$ para que los ";" de adentro no corten el trigger.
-- La app avisa el origen y el responsable con @bitacora_origen y @bitacora_responsable.
-- Si nadie los define (un UPDATE directo en SQL), el origen queda como 'manual'.
-- Se usa USER() porque dentro de un trigger CURRENT_USER() devolvería quien creó el trigger.
DELIMITER $$

CREATE TRIGGER trg_usuarios_bitacora
AFTER UPDATE ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.puntos <> OLD.puntos THEN
        INSERT INTO bitacora (id_usuario, puntos_antes, puntos_despues, origen, id_responsable, usuario_bd)
        VALUES (NEW.id_usuario, OLD.puntos, NEW.puntos,
                COALESCE(@bitacora_origen, 'manual'), @bitacora_responsable, USER());
    END IF;
END$$

DELIMITER ;
