namespace PatientAppointments.Models
{
    /// <summary>Дәрігер (Doctors кестесі)</summary>
    public class Doctor
    {
        public int Id { get; set; }
        public string FullName { get; set; } = string.Empty;   // Аты-жөні
        public string Specialty { get; set; } = string.Empty;  // Мамандығы
        public string Cabinet { get; set; } = string.Empty;    // Кабинет нөмірі

        public List<Appointment> Appointments { get; set; } = new();
    }

    /// <summary>Пациент (Patients кестесі)</summary>
    public class Patient
    {
        public int Id { get; set; }
        public string FullName { get; set; } = string.Empty;   // Аты-жөні
        public int Age { get; set; }                            // Жасы
        public string Phone { get; set; } = string.Empty;      // Телефоны

        public List<Appointment> Appointments { get; set; } = new();
    }

    /// <summary>Қабылдауға жазылу (Appointments кестесі)</summary>
    public class Appointment
    {
        public int Id { get; set; }
        public DateTime Date { get; set; }                      // Қабылдау күні мен уақыты
        public string Complaint { get; set; } = string.Empty;  // Шағымы

        public int PatientId { get; set; }
        public Patient Patient { get; set; } = null!;

        public int DoctorId { get; set; }
        public Doctor Doctor { get; set; } = null!;
    }
}
