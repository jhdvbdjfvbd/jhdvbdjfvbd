using PatientAppointments.Models;

namespace PatientAppointments.Data
{
    /// <summary>
    /// Емхананың бастапқы (тестілік) деректері.
    /// </summary>
    public static class ClinicData
    {
        public static List<Patient> GetPatients()
        {
            return new List<Patient>
            {
                new Patient { Id = 1,  FullName = "Әлиев Нұрлан",        Age = 34, Doctor = "Сейітова Гүлнар",  Specialty = "Терапевт",   AppointmentDate = new DateTime(2025, 12, 3, 9, 30, 0),  Complaint = "Тұмау" },
                new Patient { Id = 2,  FullName = "Қасымова Айгерім",    Age = 27, Doctor = "Омаров Ерлан",     Specialty = "Кардиолог",  AppointmentDate = new DateTime(2025, 12, 3, 11, 0, 0),  Complaint = "Жүрек қағуы" },
                new Patient { Id = 3,  FullName = "Бекова Дана",         Age = 45, Doctor = "Сейітова Гүлнар",  Specialty = "Терапевт",   AppointmentDate = new DateTime(2025, 11, 20, 10, 0, 0), Complaint = "Қан қысымы" },
                new Patient { Id = 4,  FullName = "Жұмабаев Арман",      Age = 52, Doctor = "Нұрланова Әсем",   Specialty = "Невролог",   AppointmentDate = new DateTime(2025, 12, 10, 14, 15, 0), Complaint = "Бас ауруы" },
                new Patient { Id = 5,  FullName = "Төлеуова Мадина",     Age = 19, Doctor = "Омаров Ерлан",     Specialty = "Кардиолог",  AppointmentDate = new DateTime(2025, 12, 10, 9, 0, 0),  Complaint = "Тексеру" },
                new Patient { Id = 6,  FullName = "Серікбаев Даулет",    Age = 61, Doctor = "Ахметов Бауыржан", Specialty = "Хирург",     AppointmentDate = new DateTime(2025, 10, 15, 12, 30, 0), Complaint = "Операциядан кейінгі бақылау" },
                new Patient { Id = 7,  FullName = "Мұхтарова Жанар",     Age = 38, Doctor = "Нұрланова Әсем",   Specialty = "Невролог",   AppointmentDate = new DateTime(2025, 12, 18, 16, 0, 0), Complaint = "Ұйқысыздық" },
                new Patient { Id = 8,  FullName = "Ермеков Асхат",       Age = 29, Doctor = "Сейітова Гүлнар",  Specialty = "Терапевт",   AppointmentDate = new DateTime(2025, 12, 3, 8, 45, 0),  Complaint = "Жөтел" },
                new Patient { Id = 9,  FullName = "Абдрахманова Сәуле",  Age = 56, Doctor = "Ахметов Бауыржан", Specialty = "Хирург",     AppointmentDate = new DateTime(2026, 1, 12, 10, 30, 0), Complaint = "Консультация" },
                new Patient { Id = 10, FullName = "Оспанов Тимур",       Age = 41, Doctor = "Омаров Ерлан",     Specialty = "Кардиолог",  AppointmentDate = new DateTime(2025, 12, 22, 13, 0, 0), Complaint = "ЭКГ нәтижесі" },
                new Patient { Id = 11, FullName = "Ибраева Ләззат",      Age = 33, Doctor = "Нұрланова Әсем",   Specialty = "Невролог",   AppointmentDate = new DateTime(2025, 11, 28, 15, 45, 0), Complaint = "Бас айналу" },
                new Patient { Id = 12, FullName = "Құдайбергенов Ержан", Age = 47, Doctor = "Сейітова Гүлнар",  Specialty = "Терапевт",   AppointmentDate = new DateTime(2025, 12, 27, 11, 30, 0), Complaint = "Қайта қарау" },
                new Patient { Id = 13, FullName = "Сапарова Аружан",     Age = 24, Doctor = "Ахметов Бауыржан", Specialty = "Хирург",     AppointmentDate = new DateTime(2025, 12, 10, 10, 0, 0), Complaint = "Жарақат" },
                new Patient { Id = 14, FullName = "Нұрпейісов Әділ",     Age = 66, Doctor = "Омаров Ерлан",     Specialty = "Кардиолог",  AppointmentDate = new DateTime(2026, 1, 5, 9, 15, 0),   Complaint = "Тексеру" },
                new Patient { Id = 15, FullName = "Жақсылықова Томирис", Age = 31, Doctor = "Сейітова Гүлнар",  Specialty = "Терапевт",   AppointmentDate = new DateTime(2025, 12, 18, 12, 0, 0), Complaint = "Анализ нәтижесі" },
            };
        }
    }
}
