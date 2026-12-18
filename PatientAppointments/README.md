# 8-практикалық жұмыс. Пациенттердің қабылдау күндерін бақылау

**Мақсаты:** Емханадағы дәрігер қабылдау кестесін бақылау.
**Қолданылатын LINQ операторлары:** `Where()`, `OrderBy()`, `ThenBy()`.

## Қалай ашу керек
1. Visual Studio 2022 (.NET 8 SDK) орнатылған болуы керек.
2. `PatientAppointments.sln` файлын екі рет басып ашыңыз.
3. `F5` (немесе `Ctrl+F5`) басып іске қосыңыз.

## Жоба құрылымы
```
PatientAppointments.sln
PatientAppointments/
 ├─ Models/Patient.cs                – Пациент класы
 ├─ Data/ClinicData.cs               – 15 пациенттің тестілік деректері
 ├─ Services/AppointmentService.cs   – LINQ сұраныстары (тапсырмалар)
 └─ Program.cs                       – Консольдік мәзір
```

## Тапсырмалар және шешімдер
| № | Тапсырма | Әдіс | LINQ |
|---|----------|------|------|
| 1 | Белгілі бір күнде келген пациенттер | `GetByDate` | `Where` + `OrderBy` |
| 2 | Желтоқсан айындағы пациенттер | `GetDecemberPatients` | `Where` + `OrderBy` |
| 3 | Қабылдау күндері бойынша сұрыптау | `SortByAppointmentDate` | `OrderBy` + `ThenBy` + `ThenBy` |
| 4 | Белгілі күннен кейін келгендер | `GetAfterDate` | `Where` + `OrderBy` + `ThenBy` |

### Негізгі код
```csharp
// 1. Белгілі бір күн
_patients.Where(p => p.AppointmentDate.Date == date.Date)
         .OrderBy(p => p.AppointmentDate.TimeOfDay);

// 2. Желтоқсан айы
_patients.Where(p => p.AppointmentDate.Month == 12)
         .OrderBy(p => p.AppointmentDate);

// 3. Күндер бойынша сұрыптау
_patients.OrderBy(p => p.AppointmentDate.Date)
         .ThenBy(p => p.AppointmentDate.TimeOfDay)
         .ThenBy(p => p.FullName);

// 4. Белгілі күннен кейін
_patients.Where(p => p.AppointmentDate.Date > date.Date)
         .OrderBy(p => p.AppointmentDate)
         .ThenBy(p => p.FullName);
```

## Тексеру мысалдары
- 1-тапсырма: `03.12.2025` → 3 пациент
- 2-тапсырма: `2025` → 10 пациент
- 4-тапсырма: `15.12.2025` → 6 пациент

## Қорытынды
`Where()` операторы шарт бойынша сүзуге, `OrderBy()` негізгі сұрыптауға,
`ThenBy()` қосымша (екінші, үшінші деңгейлі) сұрыптауға қолданылады.
