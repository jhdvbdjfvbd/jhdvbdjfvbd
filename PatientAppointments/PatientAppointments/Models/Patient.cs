namespace PatientAppointments.Models
{
    /// <summary>
    /// Пациенттің дәрігер қабылдауына жазылу жазбасы.
    /// </summary>
    public class Patient
    {
        public int Id { get; set; }

        /// <summary>Пациенттің аты-жөні</summary>
        public string FullName { get; set; } = string.Empty;

        /// <summary>Жасы</summary>
        public int Age { get; set; }

        /// <summary>Дәрігердің аты-жөні</summary>
        public string Doctor { get; set; } = string.Empty;

        /// <summary>Дәрігер мамандығы</summary>
        public string Specialty { get; set; } = string.Empty;

        /// <summary>Қабылдау күні мен уақыты</summary>
        public DateTime AppointmentDate { get; set; }

        /// <summary>Шағымы / диагнозы</summary>
        public string Complaint { get; set; } = string.Empty;

        public override string ToString()
        {
            return $"{Id,3} | {FullName,-24} | {Age,3} | {AppointmentDate:dd.MM.yyyy HH:mm} | {Specialty,-12} | {Doctor,-20} | {Complaint}";
        }
    }
}
