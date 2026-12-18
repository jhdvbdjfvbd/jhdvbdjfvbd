using Microsoft.EntityFrameworkCore;
using PatientAppointments.Data;
using PatientAppointments.Models;

namespace PatientAppointments.Services
{
    /// <summary>
    /// Дерекқорға жіберілетін LINQ сұраныстары: Where(), OrderBy(), ThenBy().
    /// Әр сұраныста doctorId берілсе — тек сол дәрігердің пациенттері,
    /// null болса — барлық дәрігерлердің пациенттері шығады.
    /// </summary>
    public class AppointmentService
    {
        private readonly ClinicContext _db;

        public AppointmentService(ClinicContext db) => _db = db;

        /// <summary>Барлық сұраныстардың негізі: қабылдаулар + пациент + дәрігер, қажет болса дәрігер бойынша сүзу.</summary>
        private IQueryable<Appointment> Query(int? doctorId)
        {
            return _db.Appointments
                .AsNoTracking()
                .Include(a => a.Patient)
                .Include(a => a.Doctor)
                .Where(a => doctorId == null || a.DoctorId == doctorId);
        }

        // ---------------- Дәрігерлер ----------------

        public List<Doctor> GetDoctors()
        {
            return _db.Doctors.AsNoTracking()
                .OrderBy(d => d.Specialty)
                .ThenBy(d => d.FullName)
                .ToList();
        }

        /// <summary>Дәрігерлер және олардың қабылдау саны.</summary>
        public List<(Doctor Doctor, int Count)> GetDoctorStats()
        {
            return _db.Doctors.AsNoTracking()
                .OrderBy(d => d.Specialty)
                .ThenBy(d => d.FullName)
                .Select(d => new { d, Count = d.Appointments.Count })
                .AsEnumerable()
                .Select(x => (x.d, x.Count))
                .ToList();
        }

        // ---------------- Тапсырмалар ----------------

        /// <summary>Барлық пациенттер (қабылдаулар) тізімі.</summary>
        public List<Appointment> GetAll(int? doctorId)
        {
            return Query(doctorId)
                .OrderBy(a => a.Date)
                .ThenBy(a => a.Patient.FullName)
                .ToList();
        }

        /// <summary>1-тапсырма. Белгілі бір күнде қабылдауға келген пациенттер.</summary>
        public List<Appointment> GetByDate(DateTime date, int? doctorId)
        {
            DateTime from = date.Date, to = date.Date.AddDays(1);
            return Query(doctorId)
                .Where(a => a.Date >= from && a.Date < to)
                .OrderBy(a => a.Date)
                .ThenBy(a => a.Doctor.FullName)
                .ToList();
        }

        /// <summary>
        /// 2-тапсырма. Желтоқсан айындағы пациенттер.
        /// day = null, year = null → барлық желтоқсандар;
        /// year берілсе → сол жылғы желтоқсан; day берілсе → желтоқсанның нақты күні.
        /// </summary>
        public List<Appointment> GetDecember(int? year, int? day, int? doctorId)
        {
            return Query(doctorId)
                .Where(a => a.Date.Month == 12)
                .Where(a => year == null || a.Date.Year == year)
                .Where(a => day == null || a.Date.Day == day)
                .OrderBy(a => a.Date)
                .ThenBy(a => a.Patient.FullName)
                .ToList();
        }

        /// <summary>
        /// 3-тапсырма. Қабылдау күндері бойынша сұрыптау (from–to аралығында, екеуі де міндетті емес).
        /// OrderBy — күні мен уақыты, ThenBy — дәрігер, ThenBy — пациент аты-жөні.
        /// </summary>
        public List<Appointment> SortByDate(DateTime? from, DateTime? to, int? doctorId)
        {
            DateTime? toExclusive = to?.Date.AddDays(1);
            return Query(doctorId)
                .Where(a => from == null || a.Date >= from)
                .Where(a => toExclusive == null || a.Date < toExclusive)
                .OrderBy(a => a.Date)
                .ThenBy(a => a.Doctor.FullName)
                .ThenBy(a => a.Patient.FullName)
                .ToList();
        }

        /// <summary>4-тапсырма. Белгілі бір күннен КЕЙІН (сол күн кірмейді) келген пациенттер.</summary>
        public List<Appointment> GetAfterDate(DateTime date, int? doctorId)
        {
            DateTime nextDay = date.Date.AddDays(1);
            return Query(doctorId)
                .Where(a => a.Date >= nextDay)
                .OrderBy(a => a.Date)
                .ThenBy(a => a.Patient.FullName)
                .ToList();
        }

        // ---------------- Пациенттер және жаңа жазба ----------------

        /// <summary>Пациентті аты-жөні бойынша іздеу.</summary>
        public List<Patient> FindPatients(string text)
        {
            return _db.Patients.AsNoTracking()
                .Where(p => p.FullName.Contains(text))
                .OrderBy(p => p.FullName)
                .ToList();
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
            return Query(null).First(x => x.Id == a.Id);
        }

        public (int Doctors, int Patients, int Appointments) Counts()
            => (_db.Doctors.Count(), _db.Patients.Count(), _db.Appointments.Count());
    }
}
