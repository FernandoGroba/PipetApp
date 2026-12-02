-- ============================================
-- PipetApp - Base `pipetapp` (app)
-- Ver docs/arquitectura_tecnica.md, sección 3.1
-- ============================================

CREATE DATABASE IF NOT EXISTS pipetapp
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE pipetapp;

-- --------------------------------------------
-- usuarios
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id            INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    username      VARCHAR(80)   NOT NULL,
    email         VARCHAR(120)  NOT NULL,
    password_hash VARCHAR(255)  NOT NULL,
    creado_en     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_usuarios_email (email)
);

-- --------------------------------------------
-- especies (catálogo)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS especies (
    id     TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(50)      NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_especies_nombre (nombre)
);

INSERT IGNORE INTO especies (id, nombre) VALUES (1, 'Perro'), (2, 'Gato');

-- --------------------------------------------
-- productos (pipetas)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS productos (
    id               INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    especie_id       TINYINT UNSIGNED NOT NULL,
    marca            VARCHAR(80)      NOT NULL,
    nombre           VARCHAR(120)     NOT NULL,
    principio_activo VARCHAR(120)     NOT NULL,
    peso_min         DECIMAL(5,2)     NOT NULL,
    peso_max         DECIMAL(5,2)     NOT NULL,
    duracion_dias    SMALLINT UNSIGNED NOT NULL,
    PRIMARY KEY (id),
    KEY idx_productos_especie_peso (especie_id, peso_min, peso_max),
    CONSTRAINT fk_producto_especie
        FOREIGN KEY (especie_id) REFERENCES especies(id),
    CONSTRAINT chk_producto_peso CHECK (peso_min <= peso_max),
    CONSTRAINT chk_producto_duracion CHECK (duracion_dias > 0)
);

-- --------------------------------------------
-- mascotas
-- `ultima_pipeta` ya no se guarda: sale de MAX(aplicaciones.fecha_aplicacion)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS mascotas (
    id         INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    usuario_id INT UNSIGNED     NOT NULL,
    especie_id TINYINT UNSIGNED NOT NULL,
    nombre     VARCHAR(80)      NOT NULL,
    raza       VARCHAR(80)      DEFAULT NULL,
    peso       DECIMAL(5,2)     NOT NULL,
    creado_en  DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_mascotas_usuario (usuario_id),
    CONSTRAINT fk_mascota_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_mascota_especie
        FOREIGN KEY (especie_id) REFERENCES especies(id),
    CONSTRAINT chk_mascota_peso CHECK (peso > 0)
);

-- --------------------------------------------
-- aplicaciones (historial de pipetas)
-- duracion_dias y fecha_vencimiento son un snapshot del producto
-- al momento de aplicar: si el producto cambia, el historial no.
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS aplicaciones (
    id                INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    mascota_id        INT UNSIGNED      NOT NULL,
    producto_id       INT UNSIGNED      NOT NULL,
    fecha_aplicacion  DATE              NOT NULL,
    duracion_dias     SMALLINT UNSIGNED NOT NULL,
    fecha_vencimiento DATE              NOT NULL,
    registrado_en     DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_aplicaciones_mascota_fecha (mascota_id, fecha_aplicacion),
    CONSTRAINT fk_aplicacion_mascota
        FOREIGN KEY (mascota_id) REFERENCES mascotas(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_aplicacion_producto
        FOREIGN KEY (producto_id) REFERENCES productos(id)
);
