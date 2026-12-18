using System.Globalization;
using System.Text;
using Microsoft.EntityFrameworkCore;
using PatientAppointments.Data;
using PatientAppointments.Models;
using PatientAppointments.Services;

namespace PatientAppointments
{
    /// <summary>
    /// 8-практикалық жұмыс. Пациенттердің қабылдау күндерін бақылау.
    /// Барлық деректер SQLite дерекқорында (clinic.db) сақталады,
    /// барлық әрекеттер LINQ сұраныстары (Where, OrderBy, ThenBy) арқылы орындалады.
    /// </summary>
    internal class Program
    {
        private static ClinicContext _db = null!;
        private static bool _showSql = true;   // SQL сұранысын көрсету
        private static AppointmentService _service = null!;

        private static void Main()
        {
            Console.OutputEncoding = Encoding.UTF8;
            Console.InputEncoding = Encoding.UTF8;

            _db = new ClinicContext();
            DbInitializer.Initialize(_db);
            _service = new AppointmentService(_db);

            while (true)
            {
                PrintMenu();
                string choice = Ask("Таңдауыңыз: ");
                Console.WriteLine();

                switch (choice)
                {
                    case "1": ShowAll(); break;
                    case "2": ShowByDoctor(); break;
                    case "3": Task1_ByDate(); break;
                    case "4": Task2_December(); break;
                    case "5": Task3_Sort(); break;
                    case "6": Task4_AfterDate(); break;
                    case "7": AddAppointment(); break;
                    case "8": DatabaseInfo(); break;
                    case "9":
                        _service.Syntax = _service.Syntax == LinqSyntax.Method ? LinqSyntax.Query : LinqSyntax.Method;
                        Color($"Енді сұраныстар {SyntaxName} арқылы орындалады.", ConsoleColor.Green);
                        break;
                    case "10":
                        _showSql = !_showSql;
                        Color(_showSql ? "SQL сұранысы көрсетіледі." : "SQL сұранысы көрсетілмейді.", ConsoleColor.Green);
                        break;
                    case "0":
                        _db.Dispose();
                        Console.WriteLine("Бағдарлама аяқталды. Сау болыңыз!");
                        return;
                    default:
                        Color("Қате таңдау! 0–10 аралығындағы санды енгізіңіз.", ConsoleColor.Red);
                        break;
                }
                Pause();
            }
        }

        private static void PrintMenu()
        {
            try { Console.Clear(); } catch (IOException) { }
            var (d, p, a) = _service.Counts();
            Color("╔══════════════════════════════════════════════════════════╗", ConsoleColor.Cyan);
            Color("║     ЕМХАНА: ПАЦИЕНТТЕРДІҢ ҚАБЫЛДАУ КҮНДЕРІН БАҚЫЛАУ      ║", ConsoleColor.Cyan);
            Color("╚══════════════════════════════════════════════════════════╝", ConsoleColor.Cyan);
            Color($"  Дерекқор қосылды: {ClinicContext.DbPath}", ConsoleColor.Green);
            Color($"  Кестелер: Doctors ({d}), Patients ({p}), Appointments ({a})", ConsoleColor.Green);
            Color($"  LINQ синтаксисі: {SyntaxName}", ConsoleColor.Magenta);
            Console.WriteLine();
            Console.WriteLine("  1. Барлық пациенттер тізімі");
            Console.WriteLine("  2. Дәрігерлер және олардың пациенттері");
            Console.WriteLine("  3. Белгілі бір күнде келген пациенттер");
            Console.WriteLine("  4. Желтоқсан айындағы пациенттер");
            Console.WriteLine("  5. Қабылдау күндері бойынша сұрыптау");
            Console.WriteLine("  6. Белгілі бір күннен кейін келген пациенттер");
            Console.WriteLine("  7. Жаңа пациентті қабылдауға жазу");
            Console.WriteLine("  8. Дерекқор кестелерін көру (Doctors, Patients)");
            Console.WriteLine($"  9. LINQ синтаксисін ауыстыру   [қазір: {SyntaxName}]");
            Console.WriteLine($" 10. SQL сұранысын көрсету      [{(_showSql ? "қосулы" : "өшірулі")}]");
            Console.WriteLine("  0. Шығу");
            Console.WriteLine(new string('─', 60));
        }

        // ================= Мәзір пункттері =================

        /// <summary>1. Барлық пациенттер.</summary>
        private static void ShowAll()
        {
            PrintTable("Барлық пациенттер (барлық дәрігерлер)", _service.GetAll(null));
        }

        /// <summary>2. Дәрігерді таңдау → тек сол дәрігердің пациенттері.</summary>
        private static void ShowByDoctor()
        {
            while (true)
            {
                var stats = _service.GetDoctorStats();
                Color("=== Дәрігерлер ===", ConsoleColor.Yellow);
                for (int i = 0; i < stats.Count; i++)
                {
                    var (doc, count) = stats[i];
                    Console.WriteLine($"  {i + 1}. {doc.FullName,-20} {doc.Specialty,-12} каб. {doc.Cabinet,-4} — {count} қабылдау");
                }
                Console.WriteLine("  0. Бас мәзірге оралу");

                string s = Ask("\nДәрігердің нөмірін басыңыз: ");
                if (s == "0" || s == "") return;
                if (!int.TryParse(s, out int n) || n < 1 || n > stats.Count)
                {
                    Color("Мұндай нөмір жоқ!", ConsoleColor.Red);
                    continue;
                }

                var doctor = stats[n - 1].Doctor;
                Console.WriteLine();
                PrintTable($"{doctor.FullName} ({doctor.Specialty}, каб. {doctor.Cabinet}) — пациенттері",
                           _service.GetAll(doctor.Id), hideDoctor: true);
                Pause();
                Console.WriteLine();
            }
        }

        /// <summary>3. (1-тапсырма) Белгілі бір күнде келген пациенттер.</summary>
        private static void Task1_ByDate()
        {
            Color("Белгілі бір күнде қабылдауға келген пациенттер", ConsoleColor.Yellow);
            DateTime date = ReadDate("Күнді енгізіңіз (мыс: 03.12.2026): ");
            var doctor = ChooseDoctor();

            var result = _service.GetByDate(date, doctor?.Id);
            PrintTable($"{date:dd.MM.yyyy} күні келген пациенттер — {DoctorTitle(doctor)}", result, hideDoctor: doctor != null);
        }

        /// <summary>4. (2-тапсырма) Желтоқсан айындағы пациенттер.</summary>
        private static void Task2_December()
        {
            Color("Желтоқсан айындағы пациенттер", ConsoleColor.Yellow);
            Console.WriteLine("  • барлығы   — барлық желтоқсан айындағы пациенттер");
            Console.WriteLine("  • 2026      — тек 2026 жылғы желтоқсан");
            Console.WriteLine("  • 03.12.2026 — желтоқсанның тек осы күні");

            int? year = null, day = null;
            string title;
            while (true)
            {
                string s = Ask("Сұранысыңыз: ");
                if (IsAll(s)) { title = "Желтоқсан айындағы барлық пациенттер"; break; }
                if (s.Length == 4 && int.TryParse(s, out int y)) { year = y; title = $"{y} жылғы желтоқсан айындағы пациенттер"; break; }
                if (TryParseDate(s, out DateTime d))
                {
                    if (d.Month != 12) { Color("Бұл күн желтоқсан айында емес! Желтоқсанның күнін жазыңыз.", ConsoleColor.Red); continue; }
                    year = d.Year; day = d.Day; title = $"{d:dd.MM.yyyy} (желтоқсан) күнгі пациенттер"; break;
                }
                Color("Түсінбедім. «барлығы», жыл (2026) немесе күн (03.12.2026) жазыңыз.", ConsoleColor.Red);
            }

            var doctor = ChooseDoctor();
            var result = _service.GetDecember(year, day, doctor?.Id);
            PrintTable($"{title} — {DoctorTitle(doctor)}", result, hideDoctor: doctor != null);
        }

        /// <summary>5. (3-тапсырма) Қабылдау күндері бойынша сұрыптау.</summary>
        private static void Task3_Sort()
        {
            Color("Қабылдау күндері бойынша сұрыптау", ConsoleColor.Yellow);
            Console.WriteLine("  Тек сіз жазған аралықтағы қабылдаулар күні мен уақыты бойынша реттеліп шығады.");
            Console.WriteLine("  Бір ғана күн керек болса, екі жерге де сол күнді жазыңыз.");
            DateTime from = ReadDate("  Қай күннен бастап (мыс: 01.12.2026): ");
            DateTime to = ReadDate("  Қай күнге дейін  (мыс: 10.12.2026): ");
            if (from > to) (from, to) = (to, from);
            var doctor = ChooseDoctor();

            string range = from == to ? $"{from:dd.MM.yyyy}" : $"{from:dd.MM.yyyy} – {to:dd.MM.yyyy}";
            var result = _service.SortByDate(from, to, doctor?.Id);
            PrintTable($"Күні бойынша сұрыпталған ({range}) — {DoctorTitle(doctor)}", result, hideDoctor: doctor != null);
        }

        /// <summary>6. (4-тапсырма) Белгілі бір күннен кейін келген пациенттер.</summary>
        private static void Task4_AfterDate()
        {
            Color("Белгілі бір күннен кейін келген пациенттер", ConsoleColor.Yellow);
            Console.WriteLine("  Сіз жазған күннен КЕЙІНГІ барлық қабылдаулар шығады (сол күннің өзі кірмейді).");
            Console.WriteLine("  Мысалы: 20.12.2026 жазсаңыз → 21.12.2026 және одан кейінгі пациенттер.");
            DateTime date = ReadDate("Күнді енгізіңіз: ");
            var doctor = ChooseDoctor();

            var result = _service.GetAfterDate(date, doctor?.Id);
            PrintTable($"{date:dd.MM.yyyy} күнінен кейін келген пациенттер — {DoctorTitle(doctor)}", result, hideDoctor: doctor != null);
        }

        /// <summary>7. Жаңа пациентті қабылдауға жазу (базаға сақталады).</summary>
        private static void AddAppointment()
        {
            Color("Жаңа пациентті қабылдауға жазу", ConsoleColor.Yellow);

            // 1) Дәрігер
            var doctor = ChooseDoctor(allowAll: false)!;

            // 2) Пациент: базадан іздеу немесе жаңасын тіркеу
            Patient patient;
            string name = ReadText("Пациенттің аты-жөні: ");
            var found = _service.FindPatients(name);
            if (found.Count > 0)
            {
                Console.WriteLine("Базада мұндай пациенттер бар:");
                for (int i = 0; i < found.Count; i++)
                    Console.WriteLine($"  {i + 1}. {found[i].FullName}, {found[i].Age} жас, {found[i].Phone}");
                Console.WriteLine("  0. Жоқ, жаңа пациент ретінде тіркеу");
                int k = ReadInt("Таңдаңыз: ", 0, found.Count);
                patient = k > 0 ? found[k - 1] : NewPatient(name);
            }
            else
            {
                Console.WriteLine("Базада мұндай пациент жоқ — жаңа пациент ретінде тіркеледі.");
                patient = NewPatient(name);
            }

            // 3) Күні мен уақыты (дәрігердің уақыты бос болуы керек)
            DateTime date;
            while (true)
            {
                date = ReadDateTime("Қабылдау күні мен уақыты (мыс: 25.12.2026 10:30): ");
                if (_service.IsSlotFree(doctor.Id, date)) break;
                Color($"{doctor.FullName} бұл уақытта бос емес! Басқа уақыт таңдаңыз.", ConsoleColor.Red);
            }

            // 4) Шағымы
            string complaint = ReadText("Шағымы: ");

            var a = _service.AddAppointment(patient.Id, doctor.Id, date, complaint);
            Color($"\nПациент базаға сәтті жазылды (қабылдау № {a.Id}).", ConsoleColor.Green);
            Console.WriteLine();
            PrintTable($"{doctor.FullName} — {date:dd.MM.yyyy} күнгі қабылдаулары",
                       _service.GetByDate(date, doctor.Id), hideDoctor: true);
        }

        private static Patient NewPatient(string name)
        {
            int age = ReadInt("Жасы: ", 0, 120);
            string phone = Ask("Телефоны (міндетті емес): ");
            var p = _service.AddPatient(name, age, phone);
            Color($"Жаңа пациент тіркелді (ID = {p.Id}).", ConsoleColor.Green);
            return p;
        }

        /// <summary>8. Дерекқор туралы ақпарат.</summary>
        private static void DatabaseInfo()
        {
            var (d, p, a) = _service.Counts();
            Color("=== Дерекқор ===", ConsoleColor.Yellow);
            Console.WriteLine($"Файл: {ClinicContext.DbPath}");
            Console.WriteLine($"Кестелер: Doctors ({d}), Patients ({p}), Appointments ({a})");
            Console.WriteLine();

            Color("--- Doctors (Дәрігерлер) кестесі ---", ConsoleColor.Yellow);
            Console.WriteLine($"{"Id",3} | {"FullName",-20} | {"Specialty",-12} | Cabinet");
            foreach (var doc in _db.Doctors.OrderBy(x => x.Id))
                Console.WriteLine($"{doc.Id,3} | {doc.FullName,-20} | {doc.Specialty,-12} | {doc.Cabinet}");

            Console.WriteLine();
            Color("--- Patients (Пациенттер) кестесі ---", ConsoleColor.Yellow);
            Console.WriteLine($"{"Id",3} | {"FullName",-22} | {"Age",3} | Phone");
            foreach (var pt in _db.Patients.OrderBy(x => x.Id))
                Console.WriteLine($"{pt.Id,3} | {pt.FullName,-22} | {pt.Age,3} | {pt.Phone}");

            Console.WriteLine();
            Console.WriteLine("Appointments (қабылдаулар) кестесін көру үшін мәзірдің 1-пунктін таңдаңыз.");
            Console.WriteLine();
            string s = Ask("Базаны бастапқы күйге қайтару керек пе? Қосылған жазбалар өшеді (иә/жоқ): ");
            if (s.Equals("иә", StringComparison.OrdinalIgnoreCase) || s.Equals("ия", StringComparison.OrdinalIgnoreCase))
            {
                DbInitializer.Reset(_db);
                Color("База қайта құрылды.", ConsoleColor.Green);
            }
        }

        // ================= Көмекші әдістер =================

        /// <summary>Дәрігерді таңдау. 0 — барлық дәрігерлер (null қайтарады).</summary>
        private static Doctor? ChooseDoctor(bool allowAll = true)
        {
            var doctors = _service.GetDoctors();
            Console.WriteLine(allowAll ? "Қай дәрігердің пациенттері керек?" : "Қай дәрігерге жазу керек?");
            if (allowAll) Console.WriteLine("  0. Барлық дәрігерлер");
            for (int i = 0; i < doctors.Count; i++)
                Console.WriteLine($"  {i + 1}. {doctors[i].FullName} ({doctors[i].Specialty})");

            int n = ReadInt("Нөмірін басыңыз: ", allowAll ? 0 : 1, doctors.Count);
            Console.WriteLine();
            return n == 0 ? null : doctors[n - 1];
        }

        private static string SyntaxName =>
            _service.Syntax == LinqSyntax.Method ? "Method Syntax" : "Query Syntax";

        private static string DoctorTitle(Doctor? d) => d == null ? "барлық дәрігерлер" : $"{d.FullName} ({d.Specialty})";

        /// <summary>
        /// Сұранысты базада орындап, нәтижесін кесте түрінде шығарады
        /// және базаға жіберілген SQL сұранысын көрсетеді.
        /// </summary>
        private static void PrintTable(string title, IQueryable<Appointment> query, bool hideDoctor = false)
        {
            List<Appointment> list = query.ToList();   // ← сұраныс осы жерде базада орындалады
            Color($"=== {title} ===", ConsoleColor.Yellow);
            if (list.Count == 0)
                Color("Сұраныс бойынша пациенттер табылмады.", ConsoleColor.DarkGray);
            else
                PrintRows(list, hideDoctor);

            // Қолданылған LINQ сұранысының C# коды
            Color($"\n--- Қолданылған LINQ сұраныс ({SyntaxName}) ---", ConsoleColor.Magenta);
            Color(_service.LastCode, ConsoleColor.Magenta);

            if (_showSql)
            {
                Color("\n--- Базаға жіберілген SQL сұраныс ---", ConsoleColor.DarkCyan);
                Color(query.ToQueryString(), ConsoleColor.DarkGray);
            }
        }

        private static void PrintRows(List<Appointment> list, bool hideDoctor)
        {
            string header = $"{"№",4} | {"Қабылдау",-16} | {"Пациент",-22} | {"Жас",3}";
            if (!hideDoctor) header += $" | {"Дәрігер",-18} | {"Мамандық",-11}";
            header += " | Шағымы";
            Console.WriteLine(header);
            Console.WriteLine(new string('─', hideDoctor ? 80 : 115));

            foreach (var a in list)
            {
                string row = $"{a.Id,4} | {a.Date:dd.MM.yyyy HH:mm} | {a.Patient.FullName,-22} | {a.Patient.Age,3}";
                if (!hideDoctor) row += $" | {a.Doctor.FullName,-18} | {a.Doctor.Specialty,-11}";
                row += $" | {a.Complaint}";
                Console.WriteLine(row);
            }
            Console.WriteLine(new string('─', hideDoctor ? 80 : 115));
            Color($"Барлығы: {list.Count} қабылдау, {list.Select(a => a.PatientId).Distinct().Count()} түрлі пациент", ConsoleColor.Green);
        }

        private static bool IsAll(string s) =>
            s == "" || s.Equals("барлығы", StringComparison.OrdinalIgnoreCase) ||
            s.Equals("барлыгы", StringComparison.OrdinalIgnoreCase) || s.Equals("б", StringComparison.OrdinalIgnoreCase);

        private static bool TryParseDate(string s, out DateTime d) =>
            DateTime.TryParseExact(s, new[] { "dd.MM.yyyy", "d.M.yyyy" }, CultureInfo.InvariantCulture, DateTimeStyles.None, out d);

        private static DateTime ReadDate(string prompt)
        {
            while (true)
            {
                if (TryParseDate(Ask(prompt), out DateTime d)) return d;
                Color("Күн форматы қате! Мысалы: 03.12.2026", ConsoleColor.Red);
            }
        }

        private static DateTime ReadDateTime(string prompt)
        {
            while (true)
            {
                if (DateTime.TryParseExact(Ask(prompt), new[] { "dd.MM.yyyy HH:mm", "d.M.yyyy H:mm" },
                        CultureInfo.InvariantCulture, DateTimeStyles.None, out DateTime d))
                    return d;
                Color("Формат қате! Мысалы: 25.12.2026 10:30", ConsoleColor.Red);
            }
        }

        private static int ReadInt(string prompt, int min, int max)
        {
            while (true)
            {
                if (int.TryParse(Ask(prompt), out int n) && n >= min && n <= max) return n;
                Color($"{min}-ден {max}-ге дейінгі сан енгізіңіз!", ConsoleColor.Red);
            }
        }

        private static string ReadText(string prompt)
        {
            while (true)
            {
                string s = Ask(prompt);
                if (s != "") return s;
                Color("Бос мән енгізуге болмайды!", ConsoleColor.Red);
            }
        }

        private static string Ask(string prompt)
        {
            Console.Write(prompt);
            string? s = Console.ReadLine();
            if (s == null) Environment.Exit(0);   // енгізу ағыны жабылса
            return s.Trim();
        }

        private static void Pause()
        {
            Console.WriteLine("\nЖалғастыру үшін Enter басыңыз...");
            Console.ReadLine();
        }

        private static void Color(string text, ConsoleColor color)
        {
            var old = Console.ForegroundColor;
            Console.ForegroundColor = color;
            Console.WriteLine(text);
            Console.ForegroundColor = old;
        }
    }
}
