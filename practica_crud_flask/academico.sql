CREATE DATABASE IF NOT EXISTS `academico` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE `academico`;

DROP TABLE IF EXISTS `estudiantes`;
DROP TABLE IF EXISTS `carreras`;

CREATE TABLE `carreras` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `descripcion` VARCHAR(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_carreras_nombre` (`nombre`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `estudiantes` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(80) NOT NULL,
  `apellido` VARCHAR(80) NOT NULL,
  `correo` VARCHAR(120) NOT NULL,
  `carrera_id` INT NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_estudiantes_correo` (`correo`),
  KEY `fk_estudiantes_carrera` (`carrera_id`),
  CONSTRAINT `fk_estudiantes_carrera` FOREIGN KEY (`carrera_id`) REFERENCES `carreras` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `carreras` (`id`, `nombre`, `descripcion`) VALUES
(1, 'Ingeniería de Sistemas', 'Desarrollo de software y redes'),
(2, 'Administración de Empresas', 'Gestión y finanzas'),
(3, 'Derecho', 'Ciencias jurídicas');

INSERT INTO `estudiantes` (`nombre`, `apellido`, `correo`, `carrera_id`) VALUES
('Ana', 'Mamani', 'ana.mamani@correo.com', 1),
('Luis', 'Quispe', 'luis.quispe@correo.com', 1),
('María', 'Flores', 'maria.flores@correo.com', 1),
('Carlos', 'Condori', 'carlos.condori@correo.com', 1),
('Sofía', 'Choque', 'sofia.choque@correo.com', 1),
('Jorge', 'Rojas', 'jorge.rojas@correo.com', 1),
('Lucía', 'Vargas', 'lucia.vargas@correo.com', 2),
('Pedro', 'Gutiérrez', 'pedro.gutierrez@correo.com', 2),
('Elena', 'Paz', 'elena.paz@correo.com', 2),
('Diego', 'Ramos', 'diego.ramos@correo.com', 2),
('Valeria', 'Torrez', 'valeria.torrez@correo.com', 2),
('Andrés', 'Salazar', 'andres.salazar@correo.com', 2),
('Camila', 'Mendoza', 'camila.mendoza@correo.com', 1),
('Rodrigo', 'Limachi', 'rodrigo.limachi@correo.com', 2),
('Paola', 'Villca', 'paola.villca@correo.com', 1);
