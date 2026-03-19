-- ============================================
-- PipetApp - Schema de Base de Datos
-- Normalizado en 3ra Forma Normal (3FN)
-- ============================================

CREATE DATABASE IF NOT EXISTS pipetapp
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE pipetapp;

-- --------------------------------------------
-- Tabla: usuarios
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id            INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    username      VARCHAR(80)     NOT NULL,
    email         VARCHAR(120)    NOT NULL UNIQUE,
    password_hash VARCHAR(255)    NOT NULL,
    creado_en     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
);

-- --------------------------------------------
-- Tabla: especies
-- (Catálogo normalizado — evita strings sueltos)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS especies (
    id     TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(50)      NOT NULL UNIQUE,   -- ej: 'Perro', 'Gato'
    PRIMARY KEY (id)
);

-- Datos iniciales
INSERT INTO especies (nombre) VALUES ('Perro'), ('Gato');

-- --------------------------------------------
-- Tabla: mascotas
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS mascotas (
    id            INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    usuario_id    INT UNSIGNED     NOT NULL,
    especie_id    TINYINT UNSIGNED NOT NULL,              -- FK normalizada
    nombre        VARCHAR(80)      NOT NULL,
    raza          VARCHAR(80)      DEFAULT NULL,
    peso          DECIMAL(5,2)     NOT NULL,              -- ej: 12.50 kg
    ultima_pipeta DATE             NOT NULL,
    creado_en     TIMESTAMP        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT fk_mascota_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_mascota_especie
        FOREIGN KEY (especie_id) REFERENCES especies(id)
);
