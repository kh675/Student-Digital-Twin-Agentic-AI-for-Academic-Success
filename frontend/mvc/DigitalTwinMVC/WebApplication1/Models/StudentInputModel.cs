using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System;
using Microsoft.AspNetCore.Http;

namespace DigitalTwinMVC.Models
{
    public class StudentInputModel : IValidatableObject
    {
        public string? FullName { get; set; }
        public string? Email { get; set; }
        public DateTime? DateOfBirth { get; set; }
        public string? PlaceOfBirth { get; set; }
        public string? CurrentResidence { get; set; }
        public string? CurrentResidenceCode { get; set; }
        public string? Nationality { get; set; }
        public string? NationalityCode { get; set; }
        public string? PhoneNumber { get; set; }
        public string? PhoneCountryIso { get; set; }
        public string? PhoneCountryDialCode { get; set; }
        public string? Address { get; set; }
        public string? CityGovernorate { get; set; }
        public string? Country { get; set; }
        public string? CountryCode { get; set; }
        public string University { get; set; } = "October 6th University";

        public string? Department { get; set; }
        public string? AcademicYear { get; set; }

        [Range(2026, 2100, ErrorMessage = "Graduation Year must be 2026 or later.")]
        public int? GradYear { get; set; }

        [Range(0.0, 4.0, ErrorMessage = "GPA must be a decimal number between 0.0 and 4.0.")]
        public double? GPA { get; set; }

        public IFormFile? StudentPhoto { get; set; }
        public string? StudentPhotoDataUrl { get; set; }
        public string? StudentPhotoFileName { get; set; }
        public string? StudentPhotoContentType { get; set; }
        public string? Gender { get; set; }
        public double? HeightCm { get; set; }
        public double? WeightKg { get; set; }
        public string? HairStyle { get; set; }
        public string? HairColor { get; set; }
        public string? EyeColor { get; set; }
        public string? SkinTone { get; set; }

        public List<string> CompletedCourses { get; set; } = new();
        public List<string> FavoriteSubjects { get; set; } = new();
        public string? AttendanceLevel { get; set; }

        public List<string> ProgrammingLanguages { get; set; } = new();
        public List<string> FrontendTechnologies { get; set; } = new();
        public List<string> BackendTechnologies { get; set; } = new();
        public List<string> DatabaseTechnologies { get; set; } = new();
        public List<string> DataScienceAiSkills { get; set; } = new();
        public List<string> CloudDevOpsSkills { get; set; } = new();
        public List<string> OtherTechnologies { get; set; } = new();

        public List<string> SoftSkills { get; set; } = new();
        public List<string> Languages { get; set; } = new();
        public Dictionary<string, string> LanguageLevelsByLanguage { get; set; } = new();

        public List<string> Certifications { get; set; } = new();
        public List<string> PreferredLearningPlatforms { get; set; } = new();
        public string? LearningStyle { get; set; }
        public string? LearningSpeed { get; set; }

        public string? DesiredCareerPath { get; set; }
        public List<string> PreferredJobRoles { get; set; } = new();
        public string? PreferredWorkType { get; set; }
        public string? PreferredLocation { get; set; }
        public string? PreferredCompanyType { get; set; }

        public List<string> Projects { get; set; } = new();
        public string? InternshipExperience { get; set; }
        public string? Volunteering { get; set; }
        public string? WorkExperienceLevel { get; set; }

        public List<string> Interests { get; set; } = new();
        public List<string> Hobbies { get; set; } = new();
        public List<string> InterestsAndHobbies { get; set; } = new();
        public string? ProblemSolvingPreference { get; set; }
        public string? CreativityLevel { get; set; }
        public string? Goal6Months { get; set; }
        public string? Goal2Years { get; set; }

        public int? DailyLearningHours { get; set; }
        public int? DaysPerWeek { get; set; }
        public string? EditStudentId { get; set; }
        public string? EditField { get; set; }
        public bool ReturnToPhase0 { get; set; }

        public IEnumerable<string> SelectedTechnicalSkills =>
            CleanSelection(ProgrammingLanguages)
                .Concat(CleanSelection(FrontendTechnologies))
                .Concat(CleanSelection(BackendTechnologies))
                .Concat(CleanSelection(DatabaseTechnologies))
                .Concat(CleanSelection(DataScienceAiSkills))
                .Concat(CleanSelection(CloudDevOpsSkills))
                .Concat(CleanSelection(OtherTechnologies))
                .Distinct();

        public IEnumerable<ValidationResult> Validate(ValidationContext validationContext)
        {
            if (!GradYear.HasValue)
            {
                yield return new ValidationResult("Graduation Year is required.", new[] { nameof(GradYear) });
            }
            else if (GradYear < 2026 || GradYear > 2100)
            {
                yield return new ValidationResult("Graduation Year must be 2026 or later.", new[] { nameof(GradYear) });
            }

            if (!GPA.HasValue)
            {
                yield return new ValidationResult("GPA is required.", new[] { nameof(GPA) });
            }
            else if (GPA < 0 || GPA > 4)
            {
                yield return new ValidationResult("GPA must be between 0.0 and 4.0.", new[] { nameof(GPA) });
            }

            if (StudentPhoto == null && string.IsNullOrWhiteSpace(StudentPhotoDataUrl))
            {
                yield return new ValidationResult("Student Photo is required.", new[] { nameof(StudentPhoto) });
            }
            else if (StudentPhoto != null && !StudentPhoto.ContentType.StartsWith("image/"))
            {
                yield return new ValidationResult("Student Photo must be an image file.", new[] { nameof(StudentPhoto) });
            }

            foreach (var result in RequirePositiveNumber(HeightCm, nameof(HeightCm), "Height is required."))
            {
                yield return result;
            }
            if (HeightCm is < 80 or > 230)
            {
                yield return new ValidationResult("Height (cm) must be between 80 and 230.", new[] { nameof(HeightCm) });
            }

            foreach (var result in RequirePositiveNumber(WeightKg, nameof(WeightKg), "Weight is required."))
            {
                yield return result;
            }

            foreach (var result in RequireTextFields(
                (FullName, nameof(FullName), "Full Name is required."),
                (Department, nameof(Department), "Department is required."),
                (AcademicYear, nameof(AcademicYear), "Academic Year is required."),
                (PlaceOfBirth, nameof(PlaceOfBirth), "Place of Birth is required."),
                (CurrentResidence, nameof(CurrentResidence), "Current Residence is required."),
                (Nationality, nameof(Nationality), "Nationality is required."),
                (PhoneNumber, nameof(PhoneNumber), "Phone Number is required."),
                (Address, nameof(Address), "Address is required."),
                (CityGovernorate, nameof(CityGovernorate), "City / Governorate is required."),
                (Country, nameof(Country), "Country is required."),
                (University, nameof(University), "University is required."),
                (Gender, nameof(Gender), "Gender is required."),
                (HairStyle, nameof(HairStyle), "Hair Style is required."),
                (HairColor, nameof(HairColor), "Hair Color is required."),
                (EyeColor, nameof(EyeColor), "Eye Color is required."),
                (SkinTone, nameof(SkinTone), "Skin Tone is required."),
                (AttendanceLevel, nameof(AttendanceLevel), "Attendance Level is required."),
                (LearningStyle, nameof(LearningStyle), "Learning Style is required."),
                (LearningSpeed, nameof(LearningSpeed), "Learning Speed is required."),
                (DesiredCareerPath, nameof(DesiredCareerPath), "Career is required."),
                (PreferredWorkType, nameof(PreferredWorkType), "Preferred Work Type is required."),
                (PreferredLocation, nameof(PreferredLocation), "Preferred Location is required."),
                (PreferredCompanyType, nameof(PreferredCompanyType), "Preferred Company Type is required."),
                (InternshipExperience, nameof(InternshipExperience), "Internship Experience is required."),
                (Volunteering, nameof(Volunteering), "Volunteering is required."),
                (WorkExperienceLevel, nameof(WorkExperienceLevel), "Work Experience Level is required."),
                (ProblemSolvingPreference, nameof(ProblemSolvingPreference), "Problem-Solving Preference is required."),
                (CreativityLevel, nameof(CreativityLevel), "Creativity Level is required."),
                (Goal6Months, nameof(Goal6Months), "6-Month Goal is required."),
                (Goal2Years, nameof(Goal2Years), "2-Year Goal is required.")
            ))
            {
                yield return result;
            }

            if (!DateOfBirth.HasValue)
            {
                yield return new ValidationResult("Date of Birth is required.", new[] { nameof(DateOfBirth) });
            }
            else if (DateOfBirth.Value.Date >= DateTime.Today)
            {
                yield return new ValidationResult("Date of Birth must be in the past.", new[] { nameof(DateOfBirth) });
            }

            if (!IsValidPhoneNumber(PhoneNumber))
            {
                yield return new ValidationResult("Enter a valid phone number with country code.", new[] { nameof(PhoneNumber) });
            }

            foreach (var result in RequireSelection(CompletedCourses, nameof(CompletedCourses), "Completed Courses is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(FavoriteSubjects, nameof(FavoriteSubjects), "Favorite Subjects is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(ProgrammingLanguages, nameof(ProgrammingLanguages), "Technical Skills is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(SoftSkills, nameof(SoftSkills), "Soft Skills is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(Languages, nameof(Languages), "Languages is required."))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(Certifications, nameof(Certifications), "Certifications is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(PreferredLearningPlatforms, nameof(PreferredLearningPlatforms), "Preferred Learning Platforms is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(PreferredJobRoles, nameof(PreferredJobRoles), "Direction is required.", noneExclusive: true))
            {
                yield return result;
            }

            var selectedPreferredRoles = CleanSelection(PreferredJobRoles).ToList();
            if (!selectedPreferredRoles.Any())
            {
                yield return new ValidationResult("Direction is required.", new[] { nameof(PreferredJobRoles) });
            }
            else if (selectedPreferredRoles.Count > 1)
            {
                yield return new ValidationResult("Select exactly one Direction.", new[] { nameof(PreferredJobRoles) });
            }

            foreach (var result in RequireSelection(Projects, nameof(Projects), "Projects is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var result in RequireSelection(InterestsAndHobbies, nameof(InterestsAndHobbies), "Interests and Hobbies is required.", noneExclusive: true))
            {
                yield return result;
            }

            foreach (var language in CleanSelection(Languages))
            {
                if (!LanguageLevelsByLanguage.TryGetValue(language, out var level) || string.IsNullOrWhiteSpace(level))
                {
                    yield return new ValidationResult($"Select a language level for {language}.", new[] { nameof(LanguageLevelsByLanguage) });
                }
            }

            if (!DailyLearningHours.HasValue || DailyLearningHours < 1 || DailyLearningHours > 24)
            {
                yield return new ValidationResult("Daily Learning Hours must be between 1 and 24.", new[] { nameof(DailyLearningHours) });
            }

            if (!DaysPerWeek.HasValue || DaysPerWeek < 1 || DaysPerWeek > 7)
            {
                yield return new ValidationResult("Days per Week must be between 1 and 7.", new[] { nameof(DaysPerWeek) });
            }
        }

        private static IEnumerable<string> CleanSelection(IEnumerable<string>? values) =>
            values?
                .Where(value => !string.IsNullOrWhiteSpace(value))
                .Select(value => value.Trim())
                .Where(value => !IsNone(value))
            ?? Enumerable.Empty<string>();

        private static bool IsNone(string? value) =>
            string.Equals(value?.Trim(), "None", System.StringComparison.OrdinalIgnoreCase);

        private static IEnumerable<ValidationResult> RequireTextFields(params (string? Value, string Field, string Message)[] fields)
        {
            foreach (var (value, field, message) in fields)
            {
                if (string.IsNullOrWhiteSpace(value))
                {
                    yield return new ValidationResult(message, new[] { field });
                }
            }
        }

        private static IEnumerable<ValidationResult> RequireSelection(
            IEnumerable<string>? values,
            string field,
            string message,
            bool noneExclusive = false)
        {
            var selected = values?.Where(value => !string.IsNullOrWhiteSpace(value)).Select(value => value.Trim()).ToList() ?? new List<string>();
            if (!selected.Any())
            {
                yield return new ValidationResult(message, new[] { field });
            }
            else if (noneExclusive && selected.Any(IsNone) && selected.Count > 1)
            {
                yield return new ValidationResult("Choose None only when no other option applies.", new[] { field });
            }
        }

        private static IEnumerable<ValidationResult> RequirePositiveNumber(double? value, string field, string message)
        {
            if (!value.HasValue)
            {
                yield return new ValidationResult(message, new[] { field });
            }
            else if (value <= 0)
            {
                yield return new ValidationResult($"{field.Replace("Cm", "").Replace("Meters", "").Replace("Kg", "")} must be greater than 0.", new[] { field });
            }
        }

        private static bool IsValidPhoneNumber(string? value)
        {
            if (string.IsNullOrWhiteSpace(value))
            {
                return false;
            }

            var phone = value.Trim();
            if (!phone.StartsWith("+", StringComparison.Ordinal))
            {
                return false;
            }

            var digits = phone[1..];
            return digits.Length is >= 7 and <= 15 && digits.All(char.IsDigit) && digits[0] != '0';
        }
    }
}
