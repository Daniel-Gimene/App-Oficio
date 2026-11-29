CREATE DATABASE IF NOT EXISTS Oficios_26;
USE Oficios_26;


CREATE TABLE IF NOT EXISTS usuarios (
    id_usuarios INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    residencia VARCHAR(50) NOT NULL,
    domicilio VARCHAR(50) NOT NULL,
    telefono VARCHAR(15) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL
);


CREATE TABLE IF NOT EXISTS profesional (
    id_profesional INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_usuarios INT UNSIGNED NOT NULL UNIQUE,
    disponible BOOLEAN DEFAULT TRUE,
    CONSTRAINT fk_profesional_usuarios FOREIGN KEY (id_usuarios)
        REFERENCES usuarios(id_usuarios)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);


CREATE TABLE IF NOT EXISTS oficios (
    id_oficio INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre_oficio VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(255) NULL
);

--  Tabla intermedia: Relaciona profesionales con sus oficios
CREATE TABLE IF NOT EXISTS profesional_oficio (
    id_profesional INT UNSIGNED NOT NULL,
    id_oficio INT UNSIGNED NOT NULL,
    PRIMARY KEY (id_profesional, id_oficio),
    CONSTRAINT fk_po_profesional FOREIGN KEY (id_profesional)
        REFERENCES profesional(id_profesional)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_po_oficio FOREIGN KEY (id_oficio)
        REFERENCES oficios(id_oficio)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);


CREATE TABLE IF NOT EXISTS metodo_pago (
    id_metodo_pago INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_usuarios INT UNSIGNED NOT NULL,
    nombre_metodo_pago VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NOT NULL,
    icono VARCHAR(50) NULL,
    color VARCHAR(7) NULL,
    comprobante TINYTEXT NULL,
    CONSTRAINT fk_metodo_pago_usuarios FOREIGN KEY (id_usuarios)
        REFERENCES usuarios(id_usuarios)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

--  
CREATE TABLE IF NOT EXISTS presupuesto (
    id_presupuesto INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_profesional INT UNSIGNED NOT NULL,
    id_usuarios INT UNSIGNED NOT NULL,
    anio SMALLINT UNSIGNED NOT NULL,
    mes TINYINT UNSIGNED NOT NULL,
    monto DECIMAL(10, 2) NOT NULL,
    observaciones TINYTEXT,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_presupuesto_profesional FOREIGN KEY (id_profesional)
        REFERENCES profesional(id_profesional)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_presupuesto_usuarios FOREIGN KEY (id_usuarios)
        REFERENCES usuarios(id_usuarios)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);