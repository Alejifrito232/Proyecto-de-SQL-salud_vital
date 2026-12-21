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

INSERT INTO paciente (identificacion, nombres, apellidos, fecha_nacimiento, calle, barrio, ciudad, categoria, id_codeudor) VALUES
    ('1012345678', 'Maria Fernanda', 'Rodriguez Paz', '1990-05-14', 'Calle 27 #4-12', 'Centro', 'Tulua', 'AFILIADO', NULL),
    ('1023456789', 'John Esteban', 'Marin Cardona', '1985-11-02', 'Carrera 4 #25-30', 'San Francisco', 'Tulua', 'AFILIADO', '1012345678'),
    ('1102345678', 'Angie Vanessa', 'Hurtado Ruiz', '1998-07-21', 'Calle 30 #6-45', 'Boston', 'Cali', 'AFILIADO', NULL),
    ('52345678', 'Lady Diane', 'Mosquera Cordoba', '1976-03-08', 'Calle 5 #10-22', 'Versalles', 'Cali', 'AFILIADO', NULL),
    ('1098765432', 'Samuel', 'Ospina Duque', '2001-09-30', 'Carrera 5 #23-67', 'Centro', 'Tulua', 'AFILIADO', NULL),
    ('1034567890', 'Diana Marcela', 'Tabares Gil', '1988-01-17', 'Calle 28 #3-11', 'Santa Teresita', 'Tulua', 'CONVENIO', NULL),
    ('1045678901', 'Fernando Ariel', 'Cuervo Zuluaga', '1970-12-05', 'Calle 15 #8-40', 'La Arcadia', 'Tulua', 'CONVENIO', '1034567890'),
    ('1056789012', 'Yurani Andrea', 'Arboleda Mina', '1995-06-23', 'Carrera 2 #45-88', 'Siloe', 'Cali', 'CONVENIO', NULL),
    ('1067890123', 'Wilson Albeiro', 'Cortes Palacios', '1962-04-11', 'Calle 9 #12-34', 'El Retiro', 'Tulua', 'CONVENIO', NULL),
    ('1078901234', 'Katherine', 'Serna Blandon', '1992-08-19', 'Carrera 6 #30-15', 'Ciudad Jardin', 'Tulua', 'CONVENIO', NULL),
    ('1089012345', 'Ever Jesus', 'Lozano Piragauta', '1958-02-27', 'Calle 45 #7-90', 'Florencia', 'Cali', 'CONVENIO', NULL),
    ('1112345670', 'Carlos Mario', 'Guevara Rios', '1980-10-03', 'Calle 20 #1-33', 'Centro', 'Tulua', 'PARTICULAR', NULL),
    ('1123456701', 'Luz Amparo', 'Sepulveda Arroyave', '1955-03-19', 'Carrera 3 #55-12', 'Guaduales', 'Tulua', 'PARTICULAR', '1112345670'),
    ('1134567012', 'Sebastian', 'Cardenas Ocampo', '2005-11-28', 'Calle 12 #9-08', 'La Floresta', 'Cali', 'PARTICULAR', NULL),
    ('1145670123', 'Marta Lucia', 'Osorio Franco', '1973-07-09', 'Carrera 8 #40-51', 'Panamericano', 'Tulua', 'PARTICULAR', NULL);

INSERT INTO paciente_telefono (id_paciente, telefono) VALUES
    ('1012345678', '310 111 2233'),
    ('1012345678', '602 4105522'),
    ('1023456789', '311 222 3344'),
    ('1102345678', '312 333 4455'),
    ('1102345678', '300 909 4512'),
    ('52345678', '313 444 5566'),
    ('1098765432', '314 555 6677'),
    ('1034567890', '315 666 7788'),
    ('1045678901', '316 777 8899'),
    ('1056789012', '317 888 9900'),
    ('1067890123', '318 999 0011'),
    ('1067890123', '602 4283311'),
    ('1078901234', '319 000 1122'),
    ('1089012345', '320 121 3456'),
    ('1112345670', '321 232 4567'),
    ('1123456701', '302 343 5678'),
    ('1134567012', '322 454 6789'),
    ('1145670123', '310 565 7890');

INSERT INTO afiliado (id_paciente, codigo_aseguradora, numero_afiliacion) VALUES
    ('1012345678', 'ASEG01', 'AF-2019-0001'),
    ('1023456789', 'ASEG02', 'ST-889-221'),
    ('1102345678', 'ASEG01', 'AF-2021-0154'),
    ('52345678', 'ASEG03', 'CO-552-018'),
    ('1098765432', 'ASEG02', 'ST-771-902');

INSERT INTO paciente_convenio (id_paciente, codigo_convenio, codigo_carnet) VALUES
    ('1034567890', 'CNV01', 'CAR-0001'),
    ('1045678901', 'CNV01', 'CAR-0002'),
    ('1089012345', 'CNV01', 'CAR-0003'),
    ('1056789012', 'CNV02', 'AG-1101'),
    ('1067890123', 'CNV02', 'AG-1102'),
    ('1078901234', 'CNV03', 'TR-2201');


INSERT INTO consulta (codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada, descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo) OVERRIDING SYSTEM VALUE VALUES
    (1,  CURRENT_DATE - 88, '08:00', 'FINALIZADA', NULL, '07:58', 0,   45000,  '1012345678', 'M001', 'TC01'),
    (2,  CURRENT_DATE - 85, '09:00', 'FINALIZADA', NULL, '09:03', 15,  45000,  '1034567890', 'M001', 'TC01'),
    (3,  CURRENT_DATE - 82, '15:00', 'FINALIZADA', NULL, '14:55', 25,  120000, '1056789012', 'M005', 'TC04'),
    (4,  CURRENT_DATE - 78, '10:00', 'FINALIZADA', NULL, '10:07', 0,   90000,  '1112345670', 'M002', 'TC02'),
    (5,  CURRENT_DATE - 75, '14:00', 'FINALIZADA', NULL, '14:02', 0,   70000,  '1102345678', 'M003', 'TC03'),
    (6,  CURRENT_DATE - 70, '08:30', 'FINALIZADA', NULL, '08:25', 20,  90000,  '1089012345', 'M002', 'TC02'),
    (7,  CURRENT_DATE - 64, '11:00', 'FINALIZADA', NULL, '11:05', 0,   45000,  '1098765432', 'M008', 'TC01'),
    (8,  CURRENT_DATE - 60, '16:00', 'FINALIZADA', NULL, '15:58', 10,  70000,  '1045678901', 'M003', 'TC03'),
    (9,  CURRENT_DATE - 55, '09:00', 'FINALIZADA', 1,    '09:00', 0,   120000, '1123456701', 'M005', 'TC04'),
    (10, CURRENT_DATE - 48, '08:00', 'FINALIZADA', NULL, '07:57', 0,   45000,  '1023456789', 'M001', 'TC01'),
    (11, CURRENT_DATE - 42, '09:30', 'FINALIZADA', NULL, '09:34', 10,  45000,  '1067890123', 'M008', 'TC01'),
    (12, CURRENT_DATE - 35, '14:00', 'FINALIZADA', NULL, '14:01', 0,   90000,  '1078901234', 'M002', 'TC02'),
    (38, CURRENT_DATE - 25, '10:30', 'FINALIZADA', NULL, '10:26', 0,   45000,  '52345678',   'M008', 'TC01'),
    (40, CURRENT_DATE - 10, '11:00', 'FINALIZADA', NULL, '10:58', 20,  90000,  '1034567890', 'M002', 'TC02');

INSERT INTO consulta (codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada, descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo) OVERRIDING SYSTEM VALUE VALUES
    (13, CURRENT_DATE - 90, '10:30', 'CANCELADA', NULL, NULL, 0,  45000,  '1012345678', 'M001', 'TC01'),
    (14, CURRENT_DATE - 80, '14:30', 'CANCELADA', NULL, NULL, 20, 90000,  '1045678901', 'M002', 'TC02'),
    (15, CURRENT_DATE - 72, '08:30', 'CANCELADA', NULL, NULL, 0,  45000,  '1134567012', 'M005', 'TC01'),
    (16, CURRENT_DATE - 66, '11:00', 'CANCELADA', NULL, NULL, 0,  70000,  '52345678',   'M003', 'TC03'),
    (17, CURRENT_DATE - 52, '09:00', 'CANCELADA', NULL, NULL, 0,  120000, '1112345670', 'M005', 'TC04'),
    (18, CURRENT_DATE - 45, '16:00', 'CANCELADA', NULL, NULL, 15, 45000,  '1089012345', 'M001', 'TC01'),
    (19, CURRENT_DATE - 33, '10:00', 'CANCELADA', NULL, NULL, 0,  90000,  '1145670123', 'M002', 'TC02'),
    (20, CURRENT_DATE - 28, '08:00', 'CANCELADA', NULL, NULL, 0,  45000,  '1102345678', 'M008', 'TC01'),
    (21, CURRENT_DATE - 20, '15:00', 'CANCELADA', NULL, NULL, 10, 45000,  '1056789012', 'M005', 'TC01'),
    (22, CURRENT_DATE - 12, '09:30', 'CANCELADA', NULL, NULL, 0,  90000,  '1078901234', 'M002', 'TC02'),
    (39, CURRENT_DATE - 18, '14:00', 'CANCELADA', NULL, NULL, 25, 120000, '1067890123', 'M005', 'TC04');

INSERT INTO consulta (codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada, descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo) OVERRIDING SYSTEM VALUE VALUES
    (23, CURRENT_DATE, '08:00', 'EN_CURSO', NULL, '08:05', 0,  45000,  '1023456789', 'M001', 'TC01'),
    (24, CURRENT_DATE, '09:00', 'EN_CURSO', NULL, '09:10', 10, 45000,  '1056789012', 'M005', 'TC01'),
    (25, CURRENT_DATE, '10:00', 'EN_CURSO', NULL, '10:04', 0,  45000,  '1112345670', 'M001', 'TC01'),
    (26, CURRENT_DATE, '09:30', 'EN_CURSO', 1,    '09:30', 0,  120000, '1145670123', 'M005', 'TC04'),
    (27, CURRENT_DATE, '11:00', 'EN_CURSO', 2,    '11:00', 0,  45000,  '1123456701', 'M001', 'TC01');

INSERT INTO consulta (codigo_consulta, fecha, hora, estado, numero_turno, hora_llegada, descuento_aplicado, costo_aplicado, id_paciente, id_medico, codigo_tipo) OVERRIDING SYSTEM VALUE VALUES
    (28, CURRENT_DATE,     '11:30', 'PROGRAMADA', NULL, NULL, 0,  45000,  '1012345678', 'M005', 'TC01'),
    (29, CURRENT_DATE,     '11:30', 'PROGRAMADA', NULL, NULL, 15, 45000,  '1034567890', 'M001', 'TC01'),
    (30, CURRENT_DATE + 1, '08:00', 'PROGRAMADA', NULL, NULL, 0,  45000,  '1023456789', 'M001', 'TC01'),
    (31, CURRENT_DATE + 1, '09:00', 'PROGRAMADA', NULL, NULL, 0,  90000,  '1056789012', 'M002', 'TC02'),
    (32, CURRENT_DATE + 2, '14:00', 'PROGRAMADA', NULL, NULL, 0,  70000,  '1102345678', 'M003', 'TC03'),
    (33, CURRENT_DATE + 2, '08:30', 'PROGRAMADA', NULL, NULL, 0,  45000,  '1098765432', 'M008', 'TC01'),
    (34, CURRENT_DATE + 3, '10:00', 'PROGRAMADA', NULL, NULL, 20, 90000,  '1045678901', 'M002', 'TC02'),
    (35, CURRENT_DATE + 3, '09:00', 'PROGRAMADA', NULL, NULL, 15, 45000,  '1089012345', 'M001', 'TC01'),
    (36, CURRENT_DATE + 5, '14:30', 'PROGRAMADA', NULL, NULL, 0,  120000, '1123456701', 'M005', 'TC04'),
    (37, CURRENT_DATE + 5, '11:30', 'PROGRAMADA', NULL, NULL, 0,  45000,  '1134567012', 'M008', 'TC01');


INSERT INTO cargo (codigo_consulta, consecutivo, codigo_servicio, fecha_hora, cantidad, precio_unitario) VALUES
    (1,  1, 'SV01', (CURRENT_DATE - 88) + TIME '08:40', 1, 25000),
    (3,  1, 'SV08', (CURRENT_DATE - 82) + TIME '15:50', 1, 22000),
    (3,  2, 'SV01', (CURRENT_DATE - 82) + TIME '15:55', 1, 25000),
    (4,  1, 'SV05', (CURRENT_DATE - 78) + TIME '10:50', 1, 80000),
    (5,  1, 'SV06', (CURRENT_DATE - 75) + TIME '14:45', 2, 15000),
    (8,  1, 'SV02', (CURRENT_DATE - 60) + TIME '16:50', 1, 60000),
    (10, 1, 'SV01', (CURRENT_DATE - 48) + TIME '08:45', 2, 25000),
    (12, 1, 'SV07', (CURRENT_DATE - 35) + TIME '14:50', 1, 20000),
    (38, 1, 'SV04', (CURRENT_DATE - 25) + TIME '11:00', 1, 18000),
    (40, 1, 'SV03', (CURRENT_DATE - 10) + TIME '11:50', 1, 40000);
INSERT INTO factura (numero, codigo_consulta, fecha) OVERRIDING SYSTEM VALUE VALUES
    (1,  1,  CURRENT_DATE - 88),
    (2,  2,  CURRENT_DATE - 85),
    (3,  3,  CURRENT_DATE - 82),
    (4,  4,  CURRENT_DATE - 78),
    (5,  5,  CURRENT_DATE - 75),
    (6,  6,  CURRENT_DATE - 70),
    (7,  7,  CURRENT_DATE - 64),
    (8,  8,  CURRENT_DATE - 60),
    (9,  9,  CURRENT_DATE - 55),
    (10, 10, CURRENT_DATE - 48),
    (11, 11, CURRENT_DATE - 42),
    (12, 12, CURRENT_DATE - 35),
    (13, 38, CURRENT_DATE - 25),
    (14, 40, CURRENT_DATE - 10);


INSERT INTO deuda (numero_factura, fecha_registro, valor, estado) VALUES
    (3,  CURRENT_DATE - 82, 40000, 'PENDIENTE'),
    (10, CURRENT_DATE - 48, 20000, 'PENDIENTE'),
    (4,  CURRENT_DATE - 78, 50000, 'PAGADA');

SELECT setval(pg_get_serial_sequence('consulta', 'codigo_consulta'), (SELECT MAX(codigo_consulta) FROM consulta));
SELECT setval(pg_get_serial_sequence('factura', 'numero'), (SELECT MAX(numero) FROM factura));
COMMIT;