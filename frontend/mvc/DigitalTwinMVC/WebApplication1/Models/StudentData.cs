using System.ComponentModel.DataAnnotations;

namespace DigitalTwinMVC.Models
{
    public class StudentData
    {
        [Required(ErrorMessage = "Student ID is required")]
        public string StudentId { get; set; } = string.Empty;

        [Required(ErrorMessage = "Full name is required")]
        [Display(Name = "Full Name")]
        public string FullName { get; set; } = string.Empty;

        [Required(ErrorMessage = "Email is required")]
        [EmailAddress(ErrorMessage = "Invalid email address")]
        public string Email { get; set; } = string.Empty;

        [Phone(ErrorMessage = "Invalid phone number")]
        public string? Phone { get; set; }

        [Required(ErrorMessage = "Department is required")]
        public string Department { get; set; } = string.Empty;

        [Display(Name = "Academic Level")]
        public string AcademicLevel { get; set; } = "Senior";

        [Range(0.0, 4.0, ErrorMessage = "GPA must be between 0 and 4")]
        public double Gpa { get; set; }

        // Skills
        [Display(Name = "Technical Skills")]
        public List<string> TechnicalSkills { get; set; } = new();

        [Display(Name = "Soft Skills")]
        public List<string> SoftSkills { get; set; } = new();

        // Career preferences
        [Display(Name = "Career")]
        public string DesiredCareerPath { get; set; } = string.Empty;

        [Display(Name = "Preferred Track")]
        public string PreferredTrack { get; set; } = string.Empty;

        [Display(Name = "Target Company")]
        public string? TargetCompany { get; set; }

        // Projects
        public List<string> Projects { get; set; } = new();

        public string? GithubLink { get; set; }

        // Certifications
        public List<string> Certifications { get; set; } = new();
    }
}


