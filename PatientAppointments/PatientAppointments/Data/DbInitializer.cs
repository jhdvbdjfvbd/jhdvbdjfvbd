using PatientAppointments.Models;

namespace PatientAppointments.Data
{
    /// <summary>
    /// Дерекқорды құрып, бастапқы деректермен толтырады (тек база бос болғанда).
    /// </summary>
    public static class DbInitializer
    {
        public static void Initialize(ClinicContext db)
        {
            db.Database.EnsureCreated();
            if (db.Doctors.Any()) return;

            // ---------- Дәрігерлер ----------
            var doctors = new List<Doctor>
            {
                new() { FullName = "Сейітова Гүлнар",   Specialty = "Терапевт",    Cabinet = "101" },
                new() { FullName = "Омаров Ерлан",      Specialty = "Кардиолог",   Cabinet = "205" },
                new() { FullName = "Нұрланова Әсем",    Specialty = "Невролог",    Cabinet = "210" },
                new() { FullName = "Ахметов Бауыржан",  Specialty = "Хирург",      Cabinet = "112" },
                new() { FullName = "Жанұзақова Айжан",  Specialty = "Офтальмолог", Cabinet = "118" },
            };
            db.Doctors.AddRange(doctors);

            // ---------- Пациенттер ----------
            string[] names =
            {
                "Әлиев Нұрлан", "Қасымова Айгерім", "Бекова Дана", "Жұмабаев Арман", "Төлеуова Мадина",
                "Серікбаев Даулет", "Мұхтарова Жанар", "Ермеков Асхат", "Абдрахманова Сәуле", "Оспанов Тимур",
                "Ибраева Ләззат", "Құдайбергенов Ержан", "Сапарова Аружан", "Нұрпейісов Әділ", "Жақсылықова Томирис",
                "Байжанов Мирас", "Исаева Камила", "Темірбеков Санжар", "Рахимова Жұлдыз", "Ғабитов Алмас",
                "Шәкенова Индира", "Мамыров Бекзат", "Әбдіқадырова Аяулым", "Есенов Ринат", "Кенжебаева Динара",
                "Тұрсынов Олжас", "Смағұлова Перизат", "Қайратұлы Нұрасыл", "Дүйсенова Гаухар", "Бақытжанов Ильяс",
                "Әшімова Ақбота", "Жексенбаев Ғалым", "Сұлтанова Айым", "Ахмедиев Еркебұлан", "Мырзахметова Балжан",
            };
            var rnd = new Random(2026);
            var patients = names.Select(n => new Patient
            {
                FullName = n,
                Age = rnd.Next(5, 80),
                Phone = $"+7 70{rnd.Next(0, 9)} {rnd.Next(100, 999)} {rnd.Next(10, 99)} {rnd.Next(10, 99)}"
            }).ToList();
            db.Patients.AddRange(patients);

            // ---------- Шағымдар (мамандыққа сай) ----------
            var complaints = new Dictionary<string, string[]>
            {
                ["Терапевт"]    = new[] { "Тұмау", "Жөтел", "Қызу", "Анализ нәтижесі", "Қайта қарау", "Әлсіздік" },
                ["Кардиолог"]   = new[] { "Жүрек қағуы", "ЭКГ нәтижесі", "Қан қысымы", "Кеуде ауруы", "Тексеру" },
                ["Невролог"]    = new[] { "Бас ауруы", "Ұйқысыздық", "Бас айналу", "Арқа ауруы", "Тексеру" },
                ["Хирург"]      = new[] { "Жарақат", "Консультация", "Операциядан кейінгі бақылау", "Тігісті алу" },
                ["Офтальмолог"] = new[] { "Көру нашарлауы", "Көз ауруы", "Көзілдірік таңдау", "Тексеру" },
            };

            // ---------- Қабылдаулар: 2026 ж. 2 қараша — 2027 ж. 29 қаңтар ----------
            var appointments = new List<Appointment>();
            var start = new DateTime(2026, 11, 2);
            var end = new DateTime(2027, 1, 29);
            var holidays = new HashSet<DateTime>
            {
                new(2026, 12, 16), new(2026, 12, 17),   // Тәуелсіздік күні
                new(2027, 1, 1), new(2027, 1, 2),       // Жаңа жыл
            };
            for (var day = start; day <= end; day = day.AddDays(1))
            {
                if (day.DayOfWeek is DayOfWeek.Saturday or DayOfWeek.Sunday) continue;
                if (holidays.Contains(day)) continue;   // мереке күндері емхана жабық

                // 3 желтоқсан — мысал үшін көп пациенттер жазылған күн
                bool busyDay = day == new DateTime(2026, 12, 3);

                foreach (var doc in doctors)
                {
                    int count = busyDay ? rnd.Next(1, 3) : (rnd.NextDouble() < 0.30 ? rnd.Next(1, 3) : 0);
                    var usedSlots = new HashSet<int>();
                    for (int i = 0; i < count; i++)
                    {
                        int slot;
                        do slot = rnd.Next(0, 16); while (!usedSlots.Add(slot));   // 09:00–16:30, әр 30 мин
                        var list = complaints[doc.Specialty];
                        appointments.Add(new Appointment
                        {
                            Doctor = doc,
                            Patient = patients[rnd.Next(patients.Count)],
                            Date = day.AddHours(9).AddMinutes(slot * 30),
                            Complaint = list[rnd.Next(list.Length)]
                        });
                    }
                }
            }
            // ID нөмірлері хронологиялық ретпен берілсін
            db.Appointments.AddRange(appointments.OrderBy(a => a.Date).ThenBy(a => a.Doctor.FullName));
            db.SaveChanges();
        }

        /// <summary>Базаны өшіріп, бастапқы деректермен қайта құрады.</summary>
        public static void Reset(ClinicContext db)
        {
            db.Database.EnsureDeleted();
            db.ChangeTracker.Clear();
            Initialize(db);
        }
    }
}
