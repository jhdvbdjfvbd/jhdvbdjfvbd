using PatientAppointments.Models;

namespace PatientAppointments.Services
{
    /// <summary>
    /// Қабылдау кестесімен жұмыс істейтін LINQ сұраныстары.
    /// Қолданылатын операторлар: Where(), OrderBy(), ThenBy().
    /// </summary>
    public class AppointmentService
    {
        private readonly List<Patient> _patients;

        public AppointmentService(List<Patient> patients)
        {
            _patients = patients;
        }

        public IReadOnlyList<Patient> All => _patients;

        /// <summary>
        /// 1-тапсырма. Белгілі бір күнде қабылдауға келген пациенттер.
        /// Where() — күні бойынша сүзу, OrderBy() — уақыты бойынша реттеу.
        /// </summary>
        public List<Patient> GetByDate(DateTime date)
        {
            return _patients
                .Where(p => p.AppointmentDate.Date == date.Date)
                .OrderBy(p => p.AppointmentDate.TimeOfDay)
                .ToList();
        }

        /// <summary>
        /// 2-тапсырма. Желтоқсан айындағы пациенттер тізімі.
        /// year = null болса, барлық жылдардың желтоқсаны алынады.
        /// </summary>
        public List<Patient> GetDecemberPatients(int? year = null)
        {
            return _patients
                .Where(p => p.AppointmentDate.Month == 12)
                .Where(p => year == null || p.AppointmentDate.Year == year)
                .OrderBy(p => p.AppointmentDate)
                .ToList();
        }

        /// <summary>
        /// 3-тапсырма. Қабылдау күндері бойынша сұрыптау.
        /// OrderBy() — күні бойынша, ThenBy() — уақыты, содан кейін аты-жөні бойынша.
        /// </summary>
        public List<Patient> SortByAppointmentDate()
        {
            return _patients
                .OrderBy(p => p.AppointmentDate.Date)
                .ThenBy(p => p.AppointmentDate.TimeOfDay)
                .ThenBy(p => p.FullName)
                .ToList();
        }

        /// <summary>
        /// 4-тапсырма. Белгілі бір күннен кейін қабылдауға келген пациенттер.
        /// </summary>
        public List<Patient> GetAfterDate(DateTime date)
        {
            return _patients
                .Where(p => p.AppointmentDate.Date > date.Date)
                .OrderBy(p => p.AppointmentDate)
                .ThenBy(p => p.FullName)
                .ToList();
        }

        /// <summary>
        /// Қосымша: дәрігер бойынша, содан кейін күні бойынша сұрыптау (ThenBy мысалы).
        /// </summary>
        public List<Patient> SortByDoctorThenDate()
        {
            return _patients
                .OrderBy(p => p.Doctor)
                .ThenBy(p => p.AppointmentDate)
                .ToList();
        }

        /// <summary>
        /// Қосымша: жаңа пациентті қабылдауға жазу.
        /// </summary>
        public Patient Add(string fullName, int age, string doctor, string specialty, DateTime date, string complaint)
        {
            var patient = new Patient
            {
                Id = _patients.Count == 0 ? 1 : _patients.Max(p => p.Id) + 1,
                FullName = fullName,
                Age = age,
                Doctor = doctor,
                Specialty = specialty,
                AppointmentDate = date,
                Complaint = complaint
            };
            _patients.Add(patient);
            return patient;
        }
    }
}
