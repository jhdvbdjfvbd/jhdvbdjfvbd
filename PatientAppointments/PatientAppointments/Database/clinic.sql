-- ================================================================
-- Емхана дерекқоры (SQLite): clinic.db
-- 8-практикалық жұмыс. Пациенттердің қабылдау күндерін бақылау
-- Кестелер: Doctors (дәрігерлер), Patients (пациенттер),
--           Appointments (қабылдаулар: қай пациент, қай дәрігерге, қай күні)
-- Бұл скрипт ақпарат үшін: бағдарлама базаны өзі құрады және толтырады.
-- ================================================================

-- Doctors кестесі
CREATE TABLE "Doctors" (
    "Id" INTEGER NOT NULL CONSTRAINT "PK_Doctors" PRIMARY KEY AUTOINCREMENT,
    "FullName" TEXT NOT NULL,
    "Specialty" TEXT NOT NULL,
    "Cabinet" TEXT NOT NULL
);

-- Patients кестесі
CREATE TABLE "Patients" (
    "Id" INTEGER NOT NULL CONSTRAINT "PK_Patients" PRIMARY KEY AUTOINCREMENT,
    "FullName" TEXT NOT NULL,
    "Age" INTEGER NOT NULL,
    "Phone" TEXT NOT NULL
);

-- Appointments кестесі
CREATE TABLE "Appointments" (
    "Id" INTEGER NOT NULL CONSTRAINT "PK_Appointments" PRIMARY KEY AUTOINCREMENT,
    "Date" TEXT NOT NULL,
    "Complaint" TEXT NOT NULL,
    "PatientId" INTEGER NOT NULL,
    "DoctorId" INTEGER NOT NULL,
    CONSTRAINT "FK_Appointments_Doctors_DoctorId" FOREIGN KEY ("DoctorId") REFERENCES "Doctors" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_Appointments_Patients_PatientId" FOREIGN KEY ("PatientId") REFERENCES "Patients" ("Id") ON DELETE CASCADE
);

CREATE UNIQUE INDEX "IX_Appointments_DoctorId_Date" ON "Appointments" ("DoctorId", "Date");
CREATE INDEX "IX_Appointments_PatientId" ON "Appointments" ("PatientId");

-- Doctors деректері
INSERT INTO "Doctors" ("Id", "FullName", "Specialty", "Cabinet") VALUES (1,'Сейітова Гүлнар','Терапевт','101');
INSERT INTO "Doctors" ("Id", "FullName", "Specialty", "Cabinet") VALUES (2,'Омаров Ерлан','Кардиолог','205');
INSERT INTO "Doctors" ("Id", "FullName", "Specialty", "Cabinet") VALUES (3,'Нұрланова Әсем','Невролог','210');
INSERT INTO "Doctors" ("Id", "FullName", "Specialty", "Cabinet") VALUES (4,'Ахметов Бауыржан','Хирург','112');
INSERT INTO "Doctors" ("Id", "FullName", "Specialty", "Cabinet") VALUES (5,'Жанұзақова Айжан','Офтальмолог','118');

-- Patients деректері
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (1,'Әлиев Нұрлан',16,'+7 702 925 98 91');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (2,'Қасымова Айгерім',10,'+7 706 868 65 42');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (3,'Бекова Дана',73,'+7 701 467 55 21');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (4,'Жұмабаев Арман',28,'+7 704 202 56 80');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (5,'Төлеуова Мадина',5,'+7 708 456 81 33');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (6,'Серікбаев Даулет',51,'+7 707 111 23 75');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (7,'Мұхтарова Жанар',15,'+7 701 100 79 16');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (8,'Ермеков Асхат',47,'+7 702 187 36 39');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (9,'Абдрахманова Сәуле',69,'+7 705 359 58 17');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (10,'Оспанов Тимур',77,'+7 705 276 16 98');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (11,'Ибраева Ләззат',64,'+7 707 127 31 86');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (12,'Құдайбергенов Ержан',24,'+7 707 199 75 36');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (13,'Сапарова Аружан',24,'+7 705 729 89 29');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (14,'Нұрпейісов Әділ',64,'+7 701 663 48 59');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (15,'Жақсылықова Томирис',8,'+7 703 832 27 93');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (16,'Байжанов Мирас',36,'+7 705 866 74 35');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (17,'Исаева Камила',79,'+7 705 944 24 94');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (18,'Темірбеков Санжар',27,'+7 700 784 92 82');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (19,'Рахимова Жұлдыз',55,'+7 701 426 98 16');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (20,'Ғабитов Алмас',20,'+7 707 459 38 36');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (21,'Шәкенова Индира',63,'+7 708 790 55 94');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (22,'Мамыров Бекзат',33,'+7 700 850 37 48');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (23,'Әбдіқадырова Аяулым',53,'+7 700 450 49 37');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (24,'Есенов Ринат',52,'+7 706 587 93 91');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (25,'Кенжебаева Динара',58,'+7 703 734 64 88');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (26,'Тұрсынов Олжас',71,'+7 700 833 21 75');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (27,'Смағұлова Перизат',45,'+7 701 577 47 55');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (28,'Қайратұлы Нұрасыл',79,'+7 707 481 28 60');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (29,'Дүйсенова Гаухар',26,'+7 702 511 53 25');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (30,'Бақытжанов Ильяс',53,'+7 706 925 71 48');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (31,'Әшімова Ақбота',41,'+7 703 515 45 62');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (32,'Жексенбаев Ғалым',30,'+7 702 242 66 15');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (33,'Сұлтанова Айым',29,'+7 701 736 60 89');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (34,'Ахмедиев Еркебұлан',37,'+7 704 967 93 38');
INSERT INTO "Patients" ("Id", "FullName", "Age", "Phone") VALUES (35,'Мырзахметова Балжан',63,'+7 702 403 42 66');

-- Appointments деректері
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (1,'2026-11-02 10:00:00','Жарақат',30,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (2,'2026-11-02 10:30:00','Операциядан кейінгі бақылау',7,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (3,'2026-11-02 10:30:00','Бас ауруы',5,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (4,'2026-11-03 09:30:00','Тексеру',19,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (5,'2026-11-04 09:00:00','Көзілдірік таңдау',12,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (6,'2026-11-04 09:30:00','Ұйқысыздық',26,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (7,'2026-11-04 10:30:00','Тұмау',1,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (8,'2026-11-04 16:30:00','Анализ нәтижесі',13,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (9,'2026-11-05 10:00:00','Көру нашарлауы',27,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (10,'2026-11-05 10:30:00','Бас айналу',5,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (11,'2026-11-05 13:30:00','Бас айналу',4,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (12,'2026-11-05 14:30:00','Көз ауруы',4,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (13,'2026-11-06 14:00:00','Қайта қарау',13,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (14,'2026-11-09 11:00:00','Көру нашарлауы',16,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (15,'2026-11-09 13:00:00','Тексеру',25,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (16,'2026-11-09 14:00:00','Арқа ауруы',8,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (17,'2026-11-09 16:30:00','Анализ нәтижесі',19,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (18,'2026-11-10 09:00:00','Әлсіздік',12,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (19,'2026-11-10 09:30:00','Ұйқысыздық',21,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (20,'2026-11-10 11:00:00','Тұмау',18,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (21,'2026-11-10 16:30:00','Жүрек қағуы',1,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (22,'2026-11-11 11:30:00','Көзілдірік таңдау',14,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (23,'2026-11-12 11:00:00','Жүрек қағуы',14,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (24,'2026-11-12 13:00:00','Әлсіздік',7,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (25,'2026-11-12 14:30:00','Операциядан кейінгі бақылау',16,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (26,'2026-11-12 16:30:00','Қан қысымы',24,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (27,'2026-11-16 12:30:00','Жарақат',32,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (28,'2026-11-17 12:00:00','Тексеру',3,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (29,'2026-11-18 14:00:00','ЭКГ нәтижесі',21,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (30,'2026-11-18 15:00:00','Тігісті алу',20,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (31,'2026-11-19 12:00:00','Көзілдірік таңдау',9,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (32,'2026-11-19 16:00:00','Көру нашарлауы',14,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (33,'2026-11-20 12:00:00','Көзілдірік таңдау',29,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (34,'2026-11-20 16:30:00','Көз ауруы',19,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (35,'2026-11-23 09:30:00','Көзілдірік таңдау',20,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (36,'2026-11-24 11:30:00','Көру нашарлауы',27,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (37,'2026-11-24 11:30:00','Тексеру',20,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (38,'2026-11-24 14:00:00','Тексеру',3,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (39,'2026-11-24 15:30:00','Қан қысымы',8,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (40,'2026-11-25 09:30:00','Операциядан кейінгі бақылау',5,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (41,'2026-11-25 09:30:00','Қайта қарау',31,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (42,'2026-11-25 11:30:00','ЭКГ нәтижесі',23,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (43,'2026-11-25 14:30:00','Операциядан кейінгі бақылау',25,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (44,'2026-11-25 15:00:00','Жөтел',24,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (45,'2026-11-26 14:00:00','Қайта қарау',9,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (46,'2026-11-30 09:30:00','Арқа ауруы',29,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (47,'2026-11-30 10:00:00','Бас айналу',4,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (48,'2026-12-01 13:00:00','Жөтел',22,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (49,'2026-12-01 15:00:00','Тұмау',28,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (50,'2026-12-02 12:30:00','Қайта қарау',32,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (51,'2026-12-03 10:00:00','Арқа ауруы',5,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (52,'2026-12-03 11:30:00','Көру нашарлауы',33,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (53,'2026-12-03 13:00:00','Жөтел',24,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (54,'2026-12-03 13:30:00','Тігісті алу',20,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (55,'2026-12-03 13:30:00','Тексеру',27,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (56,'2026-12-03 15:30:00','Консультация',23,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (57,'2026-12-03 16:00:00','Көзілдірік таңдау',13,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (58,'2026-12-04 09:00:00','Тексеру',34,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (59,'2026-12-04 12:30:00','Қан қысымы',35,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (60,'2026-12-04 15:30:00','Тұмау',15,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (61,'2026-12-07 12:00:00','Бас ауруы',33,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (62,'2026-12-08 11:30:00','Тексеру',28,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (63,'2026-12-10 12:00:00','Консультация',22,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (64,'2026-12-10 16:00:00','Консультация',31,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (65,'2026-12-11 11:30:00','Көзілдірік таңдау',18,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (66,'2026-12-11 12:00:00','Көру нашарлауы',28,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (67,'2026-12-11 14:00:00','Кеуде ауруы',14,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (68,'2026-12-21 09:30:00','Жүрек қағуы',24,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (69,'2026-12-21 10:00:00','Тұмау',31,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (70,'2026-12-21 13:00:00','Қайта қарау',12,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (71,'2026-12-22 10:00:00','Тігісті алу',25,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (72,'2026-12-22 12:30:00','Арқа ауруы',14,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (73,'2026-12-22 13:00:00','Жарақат',13,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (74,'2026-12-22 13:00:00','Тексеру',32,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (75,'2026-12-22 13:30:00','Тексеру',35,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (76,'2026-12-23 09:30:00','Тігісті алу',34,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (77,'2026-12-23 10:30:00','Консультация',31,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (78,'2026-12-23 14:00:00','Көру нашарлауы',19,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (79,'2026-12-23 15:30:00','Көру нашарлауы',5,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (80,'2026-12-24 15:30:00','Тігісті алу',35,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (81,'2026-12-24 16:30:00','Тігісті алу',7,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (82,'2026-12-25 12:00:00','Бас ауруы',3,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (83,'2026-12-25 12:30:00','Көзілдірік таңдау',7,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (84,'2026-12-25 14:00:00','Көз ауруы',11,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (85,'2026-12-25 16:00:00','Бас ауруы',11,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (86,'2026-12-30 10:00:00','ЭКГ нәтижесі',24,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (87,'2026-12-30 10:00:00','Тұмау',12,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (88,'2026-12-30 12:30:00','Анализ нәтижесі',23,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (89,'2026-12-31 13:00:00','Қан қысымы',18,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (90,'2026-12-31 15:00:00','Қан қысымы',17,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (91,'2027-01-04 10:00:00','Тексеру',13,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (92,'2027-01-04 13:00:00','Операциядан кейінгі бақылау',23,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (93,'2027-01-04 16:00:00','Қайта қарау',10,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (94,'2027-01-04 16:30:00','Жарақат',17,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (95,'2027-01-05 10:30:00','Тексеру',1,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (96,'2027-01-05 14:30:00','Әлсіздік',14,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (97,'2027-01-05 15:00:00','Тексеру',16,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (98,'2027-01-05 15:30:00','Қайта қарау',8,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (99,'2027-01-05 16:00:00','Арқа ауруы',4,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (100,'2027-01-05 16:00:00','Қан қысымы',10,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (101,'2027-01-06 09:30:00','Бас айналу',24,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (102,'2027-01-06 16:00:00','Ұйқысыздық',28,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (103,'2027-01-07 14:00:00','Консультация',33,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (104,'2027-01-11 10:30:00','Арқа ауруы',33,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (105,'2027-01-11 13:30:00','Тексеру',30,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (106,'2027-01-12 12:30:00','Тексеру',5,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (107,'2027-01-13 09:30:00','Тігісті алу',16,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (108,'2027-01-13 10:00:00','Тексеру',12,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (109,'2027-01-13 14:30:00','Көзілдірік таңдау',34,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (110,'2027-01-14 11:00:00','Операциядан кейінгі бақылау',20,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (111,'2027-01-15 10:00:00','Ұйқысыздық',27,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (112,'2027-01-15 13:00:00','Бас ауруы',6,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (113,'2027-01-18 09:00:00','Әлсіздік',6,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (114,'2027-01-18 13:00:00','Бас ауруы',15,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (115,'2027-01-18 13:30:00','Анализ нәтижесі',11,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (116,'2027-01-18 16:30:00','Тексеру',32,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (117,'2027-01-19 09:30:00','Консультация',11,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (118,'2027-01-19 10:30:00','Операциядан кейінгі бақылау',33,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (119,'2027-01-19 16:30:00','Бас айналу',11,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (120,'2027-01-20 11:00:00','Бас айналу',6,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (121,'2027-01-20 14:30:00','Бас айналу',6,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (122,'2027-01-21 09:00:00','Тігісті алу',1,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (123,'2027-01-21 11:00:00','Кеуде ауруы',30,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (124,'2027-01-21 12:00:00','Тігісті алу',28,4);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (125,'2027-01-21 15:00:00','Тексеру',16,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (126,'2027-01-22 12:30:00','Ұйқысыздық',29,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (127,'2027-01-22 13:30:00','Бас ауруы',12,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (128,'2027-01-25 13:30:00','Бас айналу',12,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (129,'2027-01-25 16:00:00','Арқа ауруы',12,3);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (130,'2027-01-26 16:30:00','Көру нашарлауы',34,5);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (131,'2027-01-27 09:00:00','Анализ нәтижесі',7,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (132,'2027-01-27 11:00:00','Жөтел',35,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (133,'2027-01-28 10:30:00','Жөтел',4,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (134,'2027-01-28 13:30:00','ЭКГ нәтижесі',25,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (135,'2027-01-28 13:30:00','Тұмау',2,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (136,'2027-01-28 16:00:00','Жүрек қағуы',24,2);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (137,'2027-01-29 10:00:00','Тұмау',3,1);
INSERT INTO "Appointments" ("Id", "Date", "Complaint", "PatientId", "DoctorId") VALUES (138,'2027-01-29 13:00:00','Жарақат',23,4);
