using Microsoft.EntityFrameworkCore;
using PatientAppointments.Models;

namespace PatientAppointments.Data
{
    /// <summary>
    /// Емхана дерекқоры (SQLite). Файл: clinic.db — бағдарлама жанында автоматты құрылады.
    /// </summary>
    public class ClinicContext : DbContext
    {
        public DbSet<Doctor> Doctors => Set<Doctor>();
        public DbSet<Patient> Patients => Set<Patient>();
        public DbSet<Appointment> Appointments => Set<Appointment>();

        public static string DbPath => Path.Combine(AppContext.BaseDirectory, "clinic.db");

        protected override void OnConfiguring(DbContextOptionsBuilder options)
            => options.UseSqlite($"Data Source={DbPath}");

        protected override void OnModelCreating(ModelBuilder model)
        {
            model.Entity<Doctor>().ToTable("Doctors");
            model.Entity<Patient>().ToTable("Patients");
            model.Entity<Appointment>().ToTable("Appointments");

            model.Entity<Appointment>()
                .HasOne(a => a.Doctor).WithMany(d => d.Appointments).HasForeignKey(a => a.DoctorId);
            model.Entity<Appointment>()
                .HasOne(a => a.Patient).WithMany(p => p.Appointments).HasForeignKey(a => a.PatientId);

            // Бір дәрігерге бір уақытта екі пациент жазыла алмайды
            model.Entity<Appointment>().HasIndex(a => new { a.DoctorId, a.Date }).IsUnique();
        }
    }
}
