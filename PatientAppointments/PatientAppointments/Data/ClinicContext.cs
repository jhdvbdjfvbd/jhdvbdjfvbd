using Microsoft.EntityFrameworkCore;
using PatientAppointments.Models;

namespace PatientAppointments.Data
{
    /// <summary>
    /// Емхана дерекқоры (SQLite). Файл: Database/clinic.db — жоба бумасында тұрады
    /// (Visual Studio-да Solution Explorer → Database бумасында көрінеді).
    /// </summary>
    public class ClinicContext : DbContext
    {
        public DbSet<Doctor> Doctors => Set<Doctor>();
        public DbSet<Patient> Patients => Set<Patient>();
        public DbSet<Appointment> Appointments => Set<Appointment>();

        public static string DbPath { get; } = FindDbPath();

        /// <summary>
        /// Жоба бумасын (.csproj жатқан жерді) іздеп, Database/clinic.db жолын қайтарады.
        /// Табылмаса — бағдарлама жанындағы Database бумасы.
        /// </summary>
        private static string FindDbPath()
        {
            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (dir != null && !dir.GetFiles("*.csproj").Any())
                dir = dir.Parent;

            string root = dir?.FullName ?? AppContext.BaseDirectory;
            string dbDir = Path.Combine(root, "Database");
            Directory.CreateDirectory(dbDir);
            return Path.Combine(dbDir, "clinic.db");
        }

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
