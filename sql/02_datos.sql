BEGIN;


INSERT INTO aseguradora (codigo, nombre) VALUES
    ('ASEG01', 'Salud Total EPS'),
    ('ASEG02', 'Sanitas EPS'),
    ('ASEG03', 'Colsanitas');

INSERT INTO empresa (nit, nombre) VALUES
    ('900123456-7', 'Textiles el Valle SAS'),
    ('900987654-3', 'Agroindustrias del Cauca SAS'),
    ('830456789-1', 'Transportes Originario Ltda');

INSERT INTO empresa_telefono (nit, telefono) VALUES
    ('900123456-7', '602 4321100'),
    ('900123456-7', '310 220 4510'),
    ('900987654-3', '602 4325560'),
    ('900987654-3', '315 880 1230'),
    ('830456789-1', '602 4327780'),
    ('830456789-1', '300 771 4590');

INSERT INTO tipo_consulta (codigo, nombre, costo, duracion_minutos) VALUES
    ('TC01', 'General', 45000, 30),
    ('TC02', 'Especializada', 90000, 45),
    ('TC03', 'Odontologica', 70000, 40),
    ('TC04', 'Urgencias', 120000, 60);

INSERT INTO especialidad (codigo, nombre) VALUES
    ('ESP01', 'Medicina General'),
    ('ESP02', 'Cardiologia'),
    ('ESP03', 'Odontologia'),
    ('ESP04', 'Pediatria'),
    ('ESP05', 'Dermatologia'),
    ('ESP06', 'Fisioterapia');

INSERT INTO servicio (codigo, nombre, costo) VALUES
    ('SV01', 'Laboratorio clinico', 25000),
    ('SV02', 'Rayos X', 60000),
    ('SV03', 'Sesion de fisioterapia', 40000),
    ('SV04', 'Vacunacion', 18000),
    ('SV05', 'Ecografia', 80000),
    ('SV06', 'Curacion', 15000),
    ('SV07', 'Valoracion nutricional', 20000),
    ('SV08', 'Nebulizacion', 22000);


INSERT INTO medico (identificacion, nombres, apellidos, registro_medico, id_supervisor) VALUES
    ('M001', 'Carlos Arturo', 'Ospina Ramirez', 'TM-45821', NULL),
    ('M003', 'Jorge Ivan', 'Betancur Gil', 'TM-51207', NULL),
    ('M006', 'Marcela', 'Valencia Hincapie', 'TM-47702', NULL),
    ('M007', 'Julian David', 'Escobar Marulanda', 'TM-33956', NULL),
    ('M002', 'Ana Milena', 'Riascos Castro', 'TM-38114', 'M001'),
    ('M004', 'Luisa Fernanda', 'Cardona Escobar', 'TM-29540', 'M001'),
    ('M005', 'Andres Felipe', 'Quintero Londono', 'TM-60318', 'M002'),
    ('M008', 'Norma Edilma', 'Villadiego Rojas', 'TM-58123', 'M004');

INSERT INTO medico_telefono (id_medico, telefono) VALUES
    ('M001', '310 456 7890'),
    ('M001', '602 4320001'),
    ('M002', '312 908 4415'),
    ('M003', '315 220 8874'),
    ('M004', '300 771 2345'),
    ('M005', '318 654 0912'),
    ('M006', '320 145 6673'),
    ('M007', '311 887 4420'),
    ('M008', '314 200 5567');

INSERT INTO medico_especialidad (id_medico, codigo_especialidad) VALUES
    ('M001', 'ESP01'),
    ('M001', 'ESP04'),
    ('M002', 'ESP02'),
    ('M003', 'ESP03'),
    ('M004', 'ESP04'),
    ('M005', 'ESP01'),
    ('M005', 'ESP02'),
    ('M006', 'ESP05'),
    ('M007', 'ESP06'),
    ('M008', 'ESP01');

INSERT INTO horario (id_medico, consecutivo, dia, hora_inicio, hora_fin) VALUES
    ('M001', 1, 1, '08:00', '12:00'),
    ('M001', 2, 2, '08:00', '12:00'),
    ('M001', 3, 3, '08:00', '12:00'),
    ('M001', 4, 4, '08:00', '12:00'),
    ('M001', 5, 5, '08:00', '12:00'),
    ('M001', 6, 6, '08:00', '12:00'),
    ('M001', 7, 1, '14:00', '18:00'),
    ('M001', 8, 2, '14:00', '18:00'),
    ('M001', 9, 3, '14:00', '18:00'),
    ('M001', 10, 4, '14:00', '18:00'),
    ('M001', 11, 5, '14:00', '18:00'),
    ('M001', 12, 7, '08:00', '12:00'),
    ('M001', 13, 7, '14:00', '18:00'),
    ('M002', 1, 1, '08:00', '12:00'),
    ('M002', 2, 2, '08:00', '12:00'),
    ('M002', 3, 3, '08:00', '12:00'),
    ('M002', 4, 1, '14:00', '18:00'),
    ('M002', 5, 2, '14:00', '18:00'),
    ('M002', 6, 3, '14:00', '18:00'),
    ('M003', 1, 1, '08:00', '12:00'),
    ('M003', 2, 3, '08:00', '12:00'),
    ('M003', 3, 5, '08:00', '12:00'),
    ('M003', 4, 1, '14:00', '18:00'),
    ('M003', 5, 3, '14:00', '18:00'),
    ('M003', 6, 5, '14:00', '18:00'),
    ('M004', 1, 2, '08:00', '12:00'),
    ('M004', 2, 4, '08:00', '12:00'),
    ('M004', 3, 2, '14:00', '18:00'),
    ('M004', 4, 4, '14:00', '18:00'),
    ('M005', 1, 1, '08:00', '12:00'),
    ('M005', 2, 2, '08:00', '12:00'),
    ('M005', 3, 3, '08:00', '12:00'),
    ('M005', 4, 4, '08:00', '12:00'),
    ('M005', 5, 5, '08:00', '12:00'),
    ('M005', 6, 1, '14:00', '18:00'),
    ('M005', 7, 3, '14:00', '18:00'),
    ('M005', 8, 5, '14:00', '18:00'),
    ('M005', 9, 6, '08:00', '12:00'),
    ('M005', 10, 7, '08:00', '12:00'),
    ('M005', 11, 7, '14:00', '18:00'),
    ('M006', 1, 4, '08:00', '12:00'),
    ('M006', 2, 5, '08:00', '12:00'),
    ('M006', 3, 6, '08:00', '12:00'),
    ('M007', 1, 1, '08:00', '12:00'),
    ('M007', 2, 3, '08:00', '12:00'),
    ('M007', 3, 5, '08:00', '12:00'),
    ('M007', 4, 2, '14:00', '18:00'),
    ('M007', 5, 4, '14:00', '18:00'),
    ('M008', 1, 1, '08:00', '12:00'),
    ('M008', 2, 2, '08:00', '12:00'),
    ('M008', 3, 4, '08:00', '12:00'),
    ('M008', 4, 5, '08:00', '12:00'),
    ('M008', 5, 1, '14:00', '18:00'),
    ('M008', 6, 4, '14:00', '18:00');


INSERT INTO convenio (codigo, nit_empresa, fecha_inicio, fecha_fin) VALUES
    ('CNV01', '900123456-7', CURRENT_DATE - 300, CURRENT_DATE + 180),
    ('CNV02', '900987654-3', CURRENT_DATE - 200, CURRENT_DATE + 145),
    ('CNV03', '830456789-1', CURRENT_DATE - 800, CURRENT_DATE - 100);

INSERT INTO convenio_beneficio (codigo_convenio, beneficio) VALUES
    ('CNV01', 'Descuento en consulta general para empleados y su familia'),
    ('CNV01', 'Examen de laboratorio periodico gratuito una vez al ano'),
    ('CNV01', 'Atencion prioritaria en el area de urgencias'),
    ('CNV02', 'Dos consultas preventivas al ano sin costo'),
    ('CNV02', 'Descuento del 25 por ciento en urgencias'),
    ('CNV03', 'Refraccion ocular gratuita una vez al ano');

INSERT INTO descuento_convenio (codigo_convenio, codigo_tipo, porcentaje) VALUES
    ('CNV01', 'TC01', 15),
    ('CNV01', 'TC02', 20),
    ('CNV01', 'TC03', 10),
    ('CNV02', 'TC01', 10),
    ('CNV02', 'TC04', 25),
    ('CNV03', 'TC02', 30);
 
COMMIT;