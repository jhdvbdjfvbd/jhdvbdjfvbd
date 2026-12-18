# 8-практикалық жұмыс. Пациенттердің қабылдау күндерін бақылау

**Мақсаты:** емханадағы дәрігер қабылдау кестесін бақылау.
**LINQ операторлары:** `Where()`, `OrderBy()`, `ThenBy()`.
**LINQ тәсілдері:** Query Syntax және Method Syntax (әр сұраныс екі тәсілмен жазылған).
**Дерекқор:** SQLite (`clinic.db`), Entity Framework Core 8 арқылы.

## Қалай ашу керек
1. Visual Studio 2022 (.NET 8 SDK) орнатылған болуы керек.
2. `PatientAppointments.sln` файлын ашыңыз.
3. `F5` басыңыз. Бірінші рет NuGet пакеті (Microsoft.EntityFrameworkCore.Sqlite) интернеттен автоматты жүктеледі.
4. Дерекқор жоба ішінде тұр: `PatientAppointments\Database\clinic.db`
   (Visual Studio-да Solution Explorer → **Database** бумасы).
   `Database\clinic.sql` — сол базаның SQL скрипті (CREATE TABLE + INSERT).
   Бағдарлама ашылғанда жоғарыда «Дерекқор қосылды: ...» деп жазылады.
   Базаны DB Browser for SQLite бағдарламасымен де ашып қарауға болады.

## Дерекқор кестелері
| Кесте | Өрістері |
|---|---|
| Doctors | Id, FullName, Specialty, Cabinet |
| Patients | Id, FullName, Age, Phone |
| Appointments | Id, Date, Complaint, PatientId → Patients, DoctorId → Doctors |

Бастапқы деректер: 5 дәрігер, 35 пациент, 138 қабылдау (02.11.2026 – 29.01.2027).

## Мәзір
| № | Пункт | Не сұрайды |
|---|---|---|
| 1 | Барлық пациенттер тізімі | — |
| 2 | Дәрігерлер және олардың пациенттері | дәрігердің нөмірі → тек сол дәрігердің пациенттері |
| 3 | Белгілі бір күнде келген пациенттер | күн + дәрігер (0 — барлығы) |
| 4 | Желтоқсан айындағы пациенттер | `барлығы` / жыл `2026` / күн `03.12.2026` + дәрігер |
| 5 | Қабылдау күндері бойынша сұрыптау | қай күннен – қай күнге дейін (міндетті) + дәрігер |
| 6 | Белгілі бір күннен кейін келгендер | күн + дәрігер (сол күннен КЕЙІНГІЛЕР) |
| 7 | Жаңа пациентті қабылдауға жазу | дәрігер, пациент, күн/уақыт, шағым → базаға сақталады |
| 8 | Дерекқор кестелерін көру / бастапқы күйге қайтару | — |
| 9 | LINQ синтаксисін ауыстыру: Method Syntax ⇄ Query Syntax | — |
| 10 | SQL сұранысын көрсету (қосу/өшіру) | — |

Әр нәтиженің астында:
- қолданылған LINQ сұранысының C# коды (Method немесе Query Syntax);
- базаға жіберілген SQL сұранысы көрсетіледі.

## Method Syntax және Query Syntax мысалы (3-тапсырма)
```csharp
// Method Syntax
db.Appointments
    .Where(a => a.DoctorId == doctorId)
    .Where(a => a.Date >= start && a.Date < end)
    .OrderBy(a => a.Date)
    .ThenBy(a => a.Doctor.FullName)
    .ThenBy(a => a.Patient.FullName);

// Query Syntax (orderby x, y, z → OrderBy + ThenBy + ThenBy)
from a in db.Appointments
where a.DoctorId == doctorId
where a.Date >= start && a.Date < end
orderby a.Date, a.Doctor.FullName, a.Patient.FullName
select a;
```

## Студенттерге қойылатын талаптарға сәйкестік
| Талап | Жобада |
|---|---|
| C# тілінде орындалуы | C#, .NET 8 |
| Query Syntax және Method Syntax | әр сұраныс екі тәсілмен, 9-пункт арқылы ауыстырылады |
| Бастапқы деректер жиыны | `Database/clinic.db` (+ `clinic.sql`): 5 дәрігер, 35 пациент, 138 қабылдау |
| Нәтижелер консольге шығарылады | иә, кесте түрінде |
| Кодтың орындалу нәтижесі көрсетіледі | нәтиже + LINQ коды + SQL сұранысы |
| Медициналық деректер ойдан алынған | барлық аты-жөндер мен шағымдар ойдан алынған |

## Жоба құрылымы
```
PatientAppointments/
 ├─ Database/clinic.db              – SQLite дерекқоры
 ├─ Database/clinic.sql             – дерекқордың SQL скрипті
 ├─ Models/Models.cs                – Doctor, Patient, Appointment кластары
 ├─ Data/ClinicContext.cs           – EF Core DbContext (SQLite)
 ├─ Data/DbInitializer.cs           – базаны құру және толтыру
 ├─ Services/AppointmentService.cs  – барлық LINQ сұраныстары
 └─ Program.cs                      – консольдік мәзір
```
