using System.Globalization;
using System.Text;
using PatientAppointments.Data;
using PatientAppointments.Models;
using PatientAppointments.Services;

namespace PatientAppointments
{
    /// <summary>
    /// 8-практикалық жұмыс. Пациенттердің қабылдау күндерін бақылау.
    /// Мақсаты: Емханадағы дәрігер қабылдау кестесін бақылау.
    /// </summary>
    internal class Program
    {
        private const string DateFormat = "dd.MM.yyyy";
        private static readonly AppointmentService Service = new(ClinicData.GetPatients());

        private static void Main()
        {
            Console.OutputEncoding = Encoding.UTF8;
            Console.InputEncoding = Encoding.UTF8;

            while (true)
            {
                PrintMenu();
                Console.Write("Таңдауыңыз: ");
                string? choice = Console.ReadLine()?.Trim();
                Console.WriteLine();

                switch (choice)
                {
                    case "1": ShowAll(); break;
                    case "2": Task1_ByDate(); break;
                    case "3": Task2_December(); break;
                    case "4": Task3_Sorted(); break;
                    case "5": Task4_AfterDate(); break;
                    case "6": Extra_ByDoctor(); break;
                    case "7": AddPatient(); break;
                    case "0":
                        Console.WriteLine("Бағдарлама аяқталды. Сау болыңыз!");
                        return;
                    default:
                        WriteColored("Қате таңдау! 0-7 аралығындағы санды енгізіңіз.", ConsoleColor.Red);
                        break;
                }

                Console.WriteLine("\nЖалғастыру үшін Enter басыңыз...");
                Console.ReadLine();
            }
        }

        private static void PrintMenu()
        {
            Console.Clear();
            WriteColored("╔══════════════════════════════════════════════════════╗", ConsoleColor.Cyan);
            WriteColored("║   ЕМХАНА: ПАЦИЕНТТЕРДІҢ ҚАБЫЛДАУ КҮНДЕРІН БАҚЫЛАУ    ║", ConsoleColor.Cyan);
            WriteColored("╚══════════════════════════════════════════════════════╝", ConsoleColor.Cyan);
            Console.WriteLine(" 1. Барлық пациенттер тізімі");
            Console.WriteLine(" 2. Белгілі бір күнде келген пациенттер     [Where]");
            Console.WriteLine(" 3. Желтоқсан айындағы пациенттер           [Where]");
            Console.WriteLine(" 4. Қабылдау күндері бойынша сұрыптау       [OrderBy, ThenBy]");
            Console.WriteLine(" 5. Белгілі күннен кейін келген пациенттер  [Where, OrderBy]");
            Console.WriteLine(" 6. Дәрігер, содан кейін күн бойынша        [OrderBy, ThenBy]");
            Console.WriteLine(" 7. Жаңа пациентті қабылдауға жазу");
            Console.WriteLine(" 0. Шығу");
            Console.WriteLine(new string('─', 56));
        }

        // ---------- Тапсырмалар ----------

        private static void ShowAll()
        {
            PrintTable("Барлық пациенттер", Service.All);
        }

        /// <summary>1. Белгілі бір күнде қабылдауға келген пациенттер.</summary>
        private static void Task1_ByDate()
        {
            DateTime date = ReadDate("Күнді енгізіңіз (мыс: 03.12.2025): ");
            var result = Service.GetByDate(date);
            PrintTable($"{date:dd.MM.yyyy} күні қабылдауға келген пациенттер", result);
        }

        /// <summary>2. Желтоқсан айындағы пациенттер.</summary>
        private static void Task2_December()
        {
            Console.Write("Жылды енгізіңіз (барлық жылдар үшін бос қалдырыңыз): ");
            string? input = Console.ReadLine()?.Trim();
            int? year = int.TryParse(input, out int y) ? y : null;

            var result = Service.GetDecemberPatients(year);
            string title = year.HasValue ? $"{year} жылғы желтоқсан айындағы пациенттер" : "Желтоқсан айындағы пациенттер";
            PrintTable(title, result);
        }

        /// <summary>3. Қабылдау күндері бойынша сұрыптау.</summary>
        private static void Task3_Sorted()
        {
            var result = Service.SortByAppointmentDate();
            PrintTable("Қабылдау күні → уақыты → аты-жөні бойынша сұрыпталған тізім", result);
        }

        /// <summary>4. Белгілі бір күннен кейін қабылдауға келген пациенттер.</summary>
        private static void Task4_AfterDate()
        {
            DateTime date = ReadDate("Күнді енгізіңіз (мыс: 15.12.2025): ");
            var result = Service.GetAfterDate(date);
            PrintTable($"{date:dd.MM.yyyy} күнінен кейін қабылдауға келген пациенттер", result);
        }

        private static void Extra_ByDoctor()
        {
            var result = Service.SortByDoctorThenDate();
            PrintTable("Дәрігер → қабылдау күні бойынша сұрыпталған тізім", result);
        }

        private static void AddPatient()
        {
            WriteColored("Жаңа пациентті тіркеу", ConsoleColor.Yellow);
            string name = ReadText("Аты-жөні: ");
            int age = ReadInt("Жасы: ");
            string doctor = ReadText("Дәрігер: ");
            string specialty = ReadText("Мамандығы: ");
            DateTime date = ReadDateTime("Қабылдау күні мен уақыты (мыс: 25.12.2025 10:30): ");
            string complaint = ReadText("Шағымы: ");

            var p = Service.Add(name, age, doctor, specialty, date, complaint);
            WriteColored($"\nПациент сәтті тіркелді (ID = {p.Id}).", ConsoleColor.Green);
        }

        // ---------- Көмекші әдістер ----------

        private static void PrintTable(string title, IEnumerable<Patient> patients)
        {
            var list = patients.ToList();
            WriteColored($"=== {title} ===", ConsoleColor.Yellow);

            if (list.Count == 0)
            {
                WriteColored("Сәйкес пациенттер табылмады.", ConsoleColor.DarkGray);
                return;
            }

            Console.WriteLine($"{"ID",3} | {"Аты-жөні",-24} | {"Жас",3} | {"Қабылдау",-16} | {"Мамандық",-12} | {"Дәрігер",-20} | Шағымы");
            Console.WriteLine(new string('─', 115));
            foreach (var p in list)
                Console.WriteLine(p);
            Console.WriteLine(new string('─', 115));
            WriteColored($"Барлығы: {list.Count} пациент", ConsoleColor.Green);
        }

        private static DateTime ReadDate(string prompt)
        {
            while (true)
            {
                Console.Write(prompt);
                if (DateTime.TryParseExact(Console.ReadLine()?.Trim(), DateFormat,
                        CultureInfo.InvariantCulture, DateTimeStyles.None, out DateTime d))
                    return d;
                WriteColored("Күн форматы қате! Мысалы: 03.12.2025", ConsoleColor.Red);
            }
        }

        private static DateTime ReadDateTime(string prompt)
        {
            while (true)
            {
                Console.Write(prompt);
                if (DateTime.TryParseExact(Console.ReadLine()?.Trim(), "dd.MM.yyyy HH:mm",
                        CultureInfo.InvariantCulture, DateTimeStyles.None, out DateTime d))
                    return d;
                WriteColored("Формат қате! Мысалы: 25.12.2025 10:30", ConsoleColor.Red);
            }
        }

        private static int ReadInt(string prompt)
        {
            while (true)
            {
                Console.Write(prompt);
                if (int.TryParse(Console.ReadLine(), out int n) && n > 0 && n < 130)
                    return n;
                WriteColored("Дұрыс сан енгізіңіз!", ConsoleColor.Red);
            }
        }

        private static string ReadText(string prompt)
        {
            while (true)
            {
                Console.Write(prompt);
                string? s = Console.ReadLine()?.Trim();
                if (!string.IsNullOrEmpty(s))
                    return s;
                WriteColored("Бос мән енгізуге болмайды!", ConsoleColor.Red);
            }
        }

        private static void WriteColored(string text, ConsoleColor color)
        {
            var old = Console.ForegroundColor;
            Console.ForegroundColor = color;
            Console.WriteLine(text);
            Console.ForegroundColor = old;
        }
    }
}
