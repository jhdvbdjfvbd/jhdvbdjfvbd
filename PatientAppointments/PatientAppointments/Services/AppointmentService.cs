using Microsoft.EntityFrameworkCore;
using PatientAppointments.Data;
using PatientAppointments.Models;

namespace PatientAppointments.Services
{
    /// <summary>LINQ сұранысын жазу тәсілі.</summary>
    public enum LinqSyntax
    {
        Method,   // Method Syntax:  db.Appointments.Where(...).OrderBy(...).ThenBy(...)
        Query     // Query Syntax:   from a in db.Appointments where ... orderby ..., ... select a
    }

    /// <summary>
    /// Дерекқорға жіберілетін LINQ сұраныстары: Where(), OrderBy(), ThenBy().
    /// Әр тапсырма ЕКІ тәсілмен жазылған: Method Syntax және Query Syntax.
    /// Әдістер IQueryable қайтарады — EF Core оны SQL сұранысына айналдырып, базада орындайды.
    /// doctorId берілсе — тек сол дәрігердің пациенттері, null болса — барлық дәрігерлердікі.
    /// </summary>
    public class AppointmentService
    {
        private readonly ClinicContext _db;

        public AppointmentService(ClinicContext db) => _db = db;

        /// <summary>Қазіргі таңдалған синтаксис (мәзірден ауыстырылады).</summary>
        public LinqSyntax Syntax { get; set; } = LinqSyntax.Method;

        /// <summary>Соңғы орындалған сұраныстың C# коды (экранға шығару үшін).</summary>
        public string LastCode { get; private set; } = string.Empty;

        // ================= Негізгі сұраныс (қабылдау + пациент + дәрігер) =================

        private IQueryable<Appointment> Base() =>
            _db.Appointments.AsNoTracking().Include(a => a.Patient).Include(a => a.Doctor);

        /// <summary>Method Syntax: дәрігер бойынша сүзу.</summary>
        private IQueryable<Appointment> ForDoctorMethod(int? doctorId) =>
            doctorId == null ? Base() : Base().Where(a => a.DoctorId == doctorId);

        /// <summary>Query Syntax: дәрігер бойынша сүзу.</summary>
        private IQueryable<Appointment> ForDoctorQuery(int? doctorId) =>
            doctorId == null
                ? from a in Base() select a
                : from a in Base() where a.DoctorId == doctorId select a;

        private static string DoctorLine(int? doctorId, bool query) =>
            doctorId == null ? "" : query ? "\n      where a.DoctorId == doctorId" : "\n    .Where(a => a.DoctorId == doctorId)";

        // ================= Тапсырмалар =================

        /// <summary>Барлық пациенттер (қабылдаулар) тізімі.</summary>
        public IQueryable<Appointment> GetAll(int? doctorId)
        {
            if (Syntax == LinqSyntax.Method)
            {
                LastCode = "db.Appointments" + DoctorLine(doctorId, false) +
                           "\n    .OrderBy(a => a.Date)\n    .ThenBy(a => a.Patient.FullName)";
                return ForDoctorMethod(doctorId)
                    .OrderBy(a => a.Date)
                    .ThenBy(a => a.Patient.FullName);
            }

            LastCode = "from a in db.Appointments" + DoctorLine(doctorId, true) +
                       "\n      orderby a.Date, a.Patient.FullName\n      select a";
            return from a in ForDoctorQuery(doctorId)
                   orderby a.Date, a.Patient.FullName
                   select a;
        }

        /// <summary>1-тапсырма. Белгілі бір күнде қабылдауға келген пациенттер.</summary>
        public IQueryable<Appointment> GetByDate(DateTime date, int? doctorId)
        {
            DateTime start = date.Date, end = date.Date.AddDays(1);

            if (Syntax == LinqSyntax.Method)
            {
                LastCode = "db.Appointments" + DoctorLine(doctorId, false) +
                           "\n    .Where(a => a.Date >= start && a.Date < end)" +
                           "\n    .OrderBy(a => a.Date)\n    .ThenBy(a => a.Doctor.FullName)";
                return ForDoctorMethod(doctorId)
                    .Where(a => a.Date >= start && a.Date < end)
                    .OrderBy(a => a.Date)
                    .ThenBy(a => a.Doctor.FullName);
            }

            LastCode = "from a in db.Appointments" + DoctorLine(doctorId, true) +
                       "\n      where a.Date >= start && a.Date < end" +
                       "\n      orderby a.Date, a.Doctor.FullName\n      select a";
            return from a in ForDoctorQuery(doctorId)
                   where a.Date >= start && a.Date < end
                   orderby a.Date, a.Doctor.FullName
                   select a;
        }

        /// <summary>
        /// 2-тапсырма. Желтоқсан айындағы пациенттер.
        /// year, day = null → барлық желтоқсан; year → сол жылғы желтоқсан; day → желтоқсанның нақты күні.
        /// </summary>
        public IQueryable<Appointment> GetDecember(int? year, int? day, int? doctorId)
        {
            if (Syntax == LinqSyntax.Method)
            {
                var q = ForDoctorMethod(doctorId).Where(a => a.Date.Month == 12);
                if (year != null) q = q.Where(a => a.Date.Year == year);
                if (day != null) q = q.Where(a => a.Date.Day == day);

                LastCode = "db.Appointments" + DoctorLine(doctorId, false) +
                           "\n    .Where(a => a.Date.Month == 12)" +
                           (year != null ? "\n    .Where(a => a.Date.Year == year)" : "") +
                           (day != null ? "\n    .Where(a => a.Date.Day == day)" : "") +
                           "\n    .OrderBy(a => a.Date)\n    .ThenBy(a => a.Patient.FullName)";
                return q.OrderBy(a => a.Date).ThenBy(a => a.Patient.FullName);
            }

            var query = from a in ForDoctorQuery(doctorId)
                        where a.Date.Month == 12
                        select a;
            if (year != null) query = from a in query where a.Date.Year == year select a;
            if (day != null) query = from a in query where a.Date.Day == day select a;

            LastCode = "from a in db.Appointments" + DoctorLine(doctorId, true) +
                       "\n      where a.Date.Month == 12" +
                       (year != null ? "\n      where a.Date.Year == year" : "") +
                       (day != null ? "\n      where a.Date.Day == day" : "") +
                       "\n      orderby a.Date, a.Patient.FullName\n      select a";
            return from a in query
                   orderby a.Date, a.Patient.FullName
                   select a;
        }

        /// <summary>
        /// 3-тапсырма. Қабылдау күндері бойынша сұрыптау — тек пайдаланушы жазған from–to аралығы.
        /// OrderBy — күні мен уақыты, ThenBy — дәрігер, ThenBy — пациент аты-жөні.
        /// </summary>
        public IQueryable<Appointment> SortByDate(DateTime from, DateTime to, int? doctorId)
        {
            DateTime start = from.Date, end = to.Date.AddDays(1);

            if (Syntax == LinqSyntax.Method)
            {
                LastCode = "db.Appointments" + DoctorLine(doctorId, false) +
                           "\n    .Where(a => a.Date >= start && a.Date < end)" +
                           "\n    .OrderBy(a => a.Date)\n    .ThenBy(a => a.Doctor.FullName)\n    .ThenBy(a => a.Patient.FullName)";
                return ForDoctorMethod(doctorId)
                    .Where(a => a.Date >= start && a.Date < end)
                    .OrderBy(a => a.Date)
                    .ThenBy(a => a.Doctor.FullName)
                    .ThenBy(a => a.Patient.FullName);
            }

            LastCode = "from a in db.Appointments" + DoctorLine(doctorId, true) +
                       "\n      where a.Date >= start && a.Date < end" +
                       "\n      orderby a.Date, a.Doctor.FullName, a.Patient.FullName\n      select a";
            return from a in ForDoctorQuery(doctorId)
                   where a.Date >= start && a.Date < end
                   orderby a.Date, a.Doctor.FullName, a.Patient.FullName
                   select a;
        }

        /// <summary>4-тапсырма. Белгілі бір күннен КЕЙІН (сол күн кірмейді) келген пациенттер.</summary>
        public IQueryable<Appointment> GetAfterDate(DateTime date, int? doctorId)
        {
            DateTime nextDay = date.Date.AddDays(1);

            if (Syntax == LinqSyntax.Method)
            {
                LastCode = "db.Appointments" + DoctorLine(doctorId, false) +
                           "\n    .Where(a => a.Date >= nextDay)" +
                           "\n    .OrderBy(a => a.Date)\n    .ThenBy(a => a.Patient.FullName)";
                return ForDoctorMethod(doctorId)
                    .Where(a => a.Date >= nextDay)
                    .OrderBy(a => a.Date)
                    .ThenBy(a => a.Patient.FullName);
            }

            LastCode = "from a in db.Appointments" + DoctorLine(doctorId, true) +
                       "\n      where a.Date >= nextDay" +
                       "\n      orderby a.Date, a.Patient.FullName\n      select a";
            return from a in ForDoctorQuery(doctorId)
                   where a.Date >= nextDay
                   orderby a.Date, a.Patient.FullName
                   select a;
        }

        // ================= Дәрігерлер =================

        public List<Doctor> GetDoctors()
        {
            if (Syntax == LinqSyntax.Method)
                return _db.Doctors.AsNoTracking()
                    .OrderBy(d => d.Specialty)
                    .ThenBy(d => d.FullName)
                    .ToList();

            return (from d in _db.Doctors.AsNoTracking()
                    orderby d.Specialty, d.FullName
                    select d).ToList();
        }

        /// <summary>Дәрігерлер және олардың қабылдау саны.</summary>
        public List<(Doctor Doctor, int Count)> GetDoctorStats()
        {
            var rows = Syntax == LinqSyntax.Method
                ? _db.Doctors.AsNoTracking()
                    .OrderBy(d => d.Specialty)
                    .ThenBy(d => d.FullName)
                    .Select(d => new { Doctor = d, Count = d.Appointments.Count })
                    .ToList()
                : (from d in _db.Doctors.AsNoTracking()
                   orderby d.Specialty, d.FullName
                   select new { Doctor = d, Count = d.Appointments.Count() })
                    .ToList();

            return rows.Select(x => (x.Doctor, x.Count)).ToList();
        }

        // ================= Пациенттер және жаңа жазба =================

        /// <summary>Пациентті аты-жөні бойынша іздеу.</summary>
        public List<Patient> FindPatients(string text)
        {
            if (Syntax == LinqSyntax.Method)
                return _db.Patients.AsNoTracking()
                    .Where(p => p.FullName.Contains(text))
                    .OrderBy(p => p.FullName)
                    .ToList();

            return (from p in _db.Patients.AsNoTracking()
                    where p.FullName.Contains(text)
                    orderby p.FullName
                    select p).ToList();
        }

        /// <summary>Дәрігердің осы уақыты бос па?</summary>
        public bool IsSlotFree(int doctorId, DateTime date)
            => !_db.Appointments.Any(a => a.DoctorId == doctorId && a.Date == date);

        public Patient AddPatient(string fullName, int age, string phone)
        {
            var p = new Patient { FullName = fullName, Age = age, Phone = phone };
            _db.Patients.Add(p);
            _db.SaveChanges();
            return p;
        }

        /// <summary>7-пункт. Пациентті дәрігер қабылдауына жазу (базаға сақталады).</summary>
        public Appointment AddAppointment(int patientId, int doctorId, DateTime date, string complaint)
        {
            var a = new Appointment { PatientId = patientId, DoctorId = doctorId, Date = date, Complaint = complaint };
            _db.Appointments.Add(a);
            _db.SaveChanges();
            return Base().First(x => x.Id == a.Id);
        }

        public (int Doctors, int Patients, int Appointments) Counts()
            => (_db.Doctors.Count(), _db.Patients.Count(), _db.Appointments.Count());
    }
}
