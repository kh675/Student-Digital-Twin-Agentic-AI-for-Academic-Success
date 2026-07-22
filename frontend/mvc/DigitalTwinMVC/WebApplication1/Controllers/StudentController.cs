using DigitalTwinMVC.Models;
using DigitalTwinMVC.Services;
using Microsoft.AspNetCore.Mvc;
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;

namespace DigitalTwinMVC.Controllers
{
    public class StudentController : Controller
    {
        private readonly DigitalTwinService _service;
        private readonly AuthApiService _auth;
        private const string LockedFieldWarning = "This option cannot be edited after creating your Digital Twin. Your roadmap was generated based on this data. To create a new roadmap, you must permanently delete your account and create a new one.";
        private static readonly HashSet<string> LockedRoadmapFields = new(StringComparer.OrdinalIgnoreCase)
        {
            "Email", "University",
            "Department", "AcademicYear", "GradYear", "GPA",
            "ProgrammingLanguages",
            "SoftSkills", "Languages", "Certifications", "PreferredLearningPlatforms",
            "LearningStyle", "LearningSpeed", "DesiredCareerPath", "PreferredJobRoles",
            "PreferredWorkType", "PreferredLocation", "PreferredCompanyType", "Projects",
            "InternshipExperience", "Volunteering", "WorkExperienceLevel", "InterestsAndHobbies",
            "ProblemSolvingPreference", "CreativityLevel", "Goal6Months",
            "Goal2Years", "DailyLearningHours", "DaysPerWeek"
        };

        private static readonly Dictionary<string, string[]> PreferredRolesByCareerPath = new(StringComparer.OrdinalIgnoreCase)
        {
            ["Software Development"] = new[] { "Frontend Developer", "Backend Developer", "Full Stack Developer", "Mobile App Developer", "Desktop Application Developer", "Software Tester / QA" },
            ["Artificial Intelligence"] = new[] { "AI Engineer", "Machine Learning Engineer", "Deep Learning Engineer", "Computer Vision Engineer", "NLP Engineer", "AI Research Assistant" },
            ["Data Science"] = new[] { "Data Analyst", "Data Scientist", "Business Intelligence Analyst", "Data Engineer", "Machine Learning Analyst" },
            ["Cybersecurity"] = new[] { "Cybersecurity Analyst", "SOC Analyst", "Penetration Tester", "Security Engineer", "Digital Forensics Analyst" },
            ["Networks"] = new[] { "Network Engineer", "Network Administrator", "Network Security Engineer", "Cloud Network Engineer", "Technical Support Network Specialist" },
            ["Cloud Computing"] = new[] { "Cloud Engineer", "DevOps Engineer", "Cloud Solutions Architect Assistant", "Cloud Security Engineer", "Site Reliability Engineer Assistant" },
            ["UI/UX Design"] = new[] { "UI Designer", "UX Designer", "Product Designer", "UX Researcher", "Frontend UI Developer" },
            ["Information Systems"] = new[] { "Business Analyst", "Systems Analyst", "ERP Specialist", "IT Project Coordinator", "IT Consultant Assistant" },
            ["Database Administration"] = new[] { "Database Administrator", "SQL Developer", "Data Warehouse Developer", "Database Security Assistant", "Database Performance Analyst" },
            ["Game Development"] = new[] { "Unity Game Developer", "Unreal Engine Developer", "Gameplay Programmer", "Game Designer", "Game Tester / QA" }
        };

        private static readonly Dictionary<string, string[]> Goals6MonthsByCareerPath = new(StringComparer.OrdinalIgnoreCase)
        {
            ["Software Development"] = new[] { "Build strong programming fundamentals", "Complete 2 software development projects", "Create a GitHub portfolio", "Improve problem-solving skills", "Prepare for a software development internship" },
            ["Artificial Intelligence"] = new[] { "Learn Python for AI", "Understand AI and machine learning fundamentals", "Build one beginner AI project", "Practice working with datasets", "Prepare for an AI-related internship" },
            ["Data Science"] = new[] { "Learn Excel, SQL, and Python basics", "Practice data cleaning and visualization", "Build dashboard or analysis projects", "Understand statistics basics", "Prepare for a data-related internship" },
            ["Cybersecurity"] = new[] { "Learn cybersecurity fundamentals", "Understand common threats and attacks", "Practice basic security tools", "Build legal security lab projects", "Prepare for a cybersecurity internship" },
            ["Networks"] = new[] { "Learn networking fundamentals", "Practice IP addressing and subnetting", "Build network simulation labs", "Understand routing and switching basics", "Prepare for a network internship" },
            ["Cloud Computing"] = new[] { "Learn cloud computing fundamentals", "Understand compute, storage, and networking services", "Practice simple cloud deployment", "Learn Linux, Git, and basic DevOps concepts", "Build one beginner cloud project" },
            ["UI/UX Design"] = new[] { "Learn UI/UX design fundamentals", "Practice wireframes and prototypes", "Learn Figma basics", "Create simple app or website designs", "Build a beginner design portfolio" },
            ["Information Systems"] = new[] { "Learn information systems fundamentals", "Practice requirement gathering", "Create process diagrams and documentation", "Understand business workflows", "Prepare for an IT or business analysis internship" },
            ["Database Administration"] = new[] { "Learn database fundamentals", "Practice SQL queries", "Understand backup, restore, and permissions", "Build database practice projects", "Prepare for a database-related internship" },
            ["Game Development"] = new[] { "Learn game development fundamentals", "Practice Unity or Unreal basics", "Build simple game mechanics", "Create one beginner game project", "Build a small game portfolio" }
        };

        private static readonly Dictionary<string, string[]> Goals2YearsByCareerPath = new(StringComparer.OrdinalIgnoreCase)
        {
            ["Software Development"] = new[] { "Become a Junior Software Developer", "Master one software development specialization", "Build production-ready applications", "Gain internship or real work experience", "Create a strong professional software portfolio" },
            ["Artificial Intelligence"] = new[] { "Become a Junior AI Engineer", "Build advanced AI projects", "Learn model deployment", "Work with real datasets and AI tools", "Prepare for AI research or industry work" },
            ["Data Science"] = new[] { "Become a Junior Data Analyst or Data Scientist", "Build a strong data portfolio", "Work with real business datasets", "Master dashboards, SQL, and analytics tools", "Gain real data project experience" },
            ["Cybersecurity"] = new[] { "Become a Junior Cybersecurity Specialist", "Work with real security tools", "Improve incident response skills", "Prepare for security certifications", "Build a professional cybersecurity portfolio" },
            ["Networks"] = new[] { "Become a Junior Network Engineer", "Manage and troubleshoot real networks", "Improve network security knowledge", "Prepare for networking certifications", "Work with enterprise network tools" },
            ["Cloud Computing"] = new[] { "Become a Junior Cloud or DevOps Engineer", "Deploy and manage cloud applications", "Build CI/CD and automation skills", "Prepare for cloud certifications", "Work with real cloud infrastructure" },
            ["UI/UX Design"] = new[] { "Become a Junior UI/UX Designer", "Build complete UX case studies", "Master design systems basics", "Work on real product design projects", "Create a professional design portfolio" },
            ["Information Systems"] = new[] { "Become a Junior Systems or Business Analyst", "Work on real information system projects", "Improve documentation and analysis skills", "Support business and technical teams", "Prepare for IT management or consulting roles" },
            ["Database Administration"] = new[] { "Become a Junior Database Specialist", "Manage and optimize databases", "Improve database security knowledge", "Work with reporting and data warehouse systems", "Prepare for database certifications" },
            ["Game Development"] = new[] { "Become a Junior Game Developer or Game Tester", "Build complete 2D or 3D games", "Improve gameplay programming or design skills", "Publish small game projects", "Work on real game development projects" }
        };

        public StudentController(DigitalTwinService service, AuthApiService auth)
        {
            _service = service;
            _auth = auth;
        }

        [HttpGet]
        public IActionResult Index()
        {
            return RedirectToAction("Index", "Home");
        }

        [HttpGet]
        public async Task<IActionResult> MyDigitalTwin()
        {
            if (!await IsAuthenticatedAsync())
            {
                return RedirectToAction("Login", "Auth", new { returnUrl = Url.Action(nameof(MyDigitalTwin), "Student") });
            }

            var profile = await _service.GetCurrentDigitalTwinAsync();
            if (!profile.HasValue)
            {
                return RedirectToAction(nameof(Create));
            }

            return View(profile.Value);
        }

        [HttpGet]
        public async Task<IActionResult> Skills()
        {
            if (!await IsAuthenticatedAsync())
            {
                return RedirectToAction("Login", "Auth", new { returnUrl = Url.Action(nameof(Skills), "Student") });
            }

            var profile = await _service.GetCurrentDigitalTwinAsync();
            if (!profile.HasValue)
            {
                return RedirectToAction(nameof(Create));
            }

            return View(profile.Value);
        }

        [HttpGet]
        public async Task<IActionResult> Roadmap()
        {
            if (!await IsAuthenticatedAsync())
            {
                return RedirectToAction("Login", "Auth", new { returnUrl = Url.Action(nameof(Roadmap), "Student") });
            }

            var profile = await _service.GetCurrentDigitalTwinAsync();
            if (!profile.HasValue)
            {
                return RedirectToAction(nameof(Create));
            }

            return View(profile.Value);
        }

        [HttpGet]
        public async Task<IActionResult> Guide()
        {
            if (!await IsAuthenticatedAsync())
            {
                return RedirectToAction("Login", "Auth", new { returnUrl = Url.Action(nameof(Guide), "Student") });
            }

            return View();
        }

        [HttpGet]
        public async Task<IActionResult> GlobalAvatarProfile()
        {
            if (!await IsAuthenticatedAsync())
            {
                return Unauthorized();
            }

            try
            {
                var profile = await _service.GetCurrentDigitalTwinAsync();
                return profile.HasValue
                    ? Content(DigitalTwinMVC.ProfileJsonSlimmer.ToJson(profile.Value), "application/json", Encoding.UTF8)
                    : NotFound();
            }
            catch
            {
                return StatusCode(502);
            }
        }

        [HttpGet]
        public async Task<IActionResult> Edit()
        {
            if (!await IsAuthenticatedAsync())
            {
                return RedirectToAction("Login", "Auth", new { returnUrl = Url.Action(nameof(Edit), "Student") });
            }

            var profile = await _service.GetCurrentDigitalTwinAsync();
            if (!profile.HasValue)
            {
                return RedirectToAction(nameof(Create));
            }

            var studentId = JsonString(profile.Value, "student_id");
            return string.IsNullOrWhiteSpace(studentId)
                ? RedirectToAction(nameof(Create))
                : RedirectToAction(nameof(Create), new { editStudentId = studentId });
        }

        [HttpGet]
        public async Task<IActionResult> MyDigitalTwinPhoto()
        {
            if (string.IsNullOrWhiteSpace(Request.Cookies["dt_token"]))
            {
                return PlaceholderTwinPhoto();
            }

            try
            {
                var profile = await _service.GetCurrentDigitalTwinAsync();
                if (profile.HasValue
                    && profile.Value.TryGetProperty("input_summary", out var input)
                    && input.ValueKind == JsonValueKind.Object)
                {
                    var dataUrl = JsonNestedString(input, "student_photo", "data_url")
                        ?? JsonNestedString(input, "avatar_payload", "student_photo", "data_url");
                    var contentType = JsonNestedString(input, "student_photo", "content_type")
                        ?? JsonNestedString(input, "avatar_payload", "student_photo", "content_type")
                        ?? "image/png";
                    var commaIndex = dataUrl?.IndexOf(',') ?? -1;
                    if (commaIndex >= 0)
                    {
                        var bytes = Convert.FromBase64String(dataUrl![(commaIndex + 1)..]);
                        return File(bytes, contentType);
                    }
                }
            }
            catch
            {
                // Fall back to the neutral icon if the saved photo cannot be read.
            }

            return PlaceholderTwinPhoto();
        }

        [HttpPost]
        public async Task<IActionResult> SaveRoadmapProgress([FromBody] JsonElement payload)
        {
            if (!await IsAuthenticatedAsync())
            {
                return Unauthorized();
            }

            var normalized = new
            {
                student_id = JsonString(payload, "student_id") ?? JsonString(payload, "studentId"),
                overall_progress = JsonInt(payload, "overall_progress") ?? JsonInt(payload, "overallProgress") ?? 0,
                completed_count = JsonInt(payload, "completed_count") ?? JsonInt(payload, "completedCount") ?? 0,
                total_count = JsonInt(payload, "total_count") ?? JsonInt(payload, "totalCount") ?? 0,
                skill_progress = JsonElementArray(payload, "skill_progress", "skillProgress"),
                learned_skill_count = JsonInt(payload, "learned_skill_count") ?? JsonInt(payload, "learnedSkillCount") ?? 0,
                missing_skill_count = JsonInt(payload, "missing_skill_count") ?? JsonInt(payload, "missingSkillCount") ?? 0,
                learned_skill_keys = JsonStringList(payload, "learned_skill_keys", "learnedSkillKeys"),
                completed_item_ids = JsonStringList(payload, "completed_item_ids", "completedItemIds"),
                committed_phase_ids = JsonStringList(payload, "committed_phase_ids", "committedPhaseIds"),
                roadmap_signature = JsonString(payload, "roadmap_signature") ?? JsonString(payload, "roadmapSignature")
            };

            var response = await _service.UpdateProgressAsync(normalized);
            return Json(response);
        }

        private IActionResult PlaceholderTwinPhoto()
        {
            const string svg = """
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">
                  <rect width="96" height="96" rx="48" fill="#e7f1ff"/>
                  <circle cx="48" cy="38" r="18" fill="#2a6df4"/>
                  <path d="M19 82c5-18 18-28 29-28s24 10 29 28" fill="#20b486"/>
                </svg>
                """;
            return File(Encoding.UTF8.GetBytes(svg), "image/svg+xml");
        }

        [HttpGet]
        public IActionResult Results(string id)
        {
            if (string.IsNullOrWhiteSpace(id))
            {
                return RedirectToAction(nameof(MyDigitalTwin));
            }

            return RedirectToAction(nameof(MyDigitalTwin));
        }

        [HttpGet]
        public async Task<IActionResult> Create(string? field, string? editStudentId, bool returnPhase0 = false)
        {
            var user = await GetAuthenticatedUserAsync();
            if (user == null)
            {
                return RedirectToAction("Login", "Auth", new
                {
                    returnUrl = Url.Action("Create", "Student", new { field, editStudentId, returnPhase0 })
                });
            }

            var currentTwin = await _service.GetCurrentDigitalTwinAsync();
            if (currentTwin.HasValue)
            {
                var currentStudentId = JsonString(currentTwin.Value, "student_id");
                if (string.IsNullOrWhiteSpace(editStudentId))
                {
                    return RedirectToAction(nameof(MyDigitalTwin));
                }

                if (!string.Equals(editStudentId, currentStudentId, StringComparison.OrdinalIgnoreCase))
                {
                    return RedirectToAction(nameof(Edit));
                }

                if (!string.IsNullOrWhiteSpace(field) && LockedRoadmapFields.Contains(field))
                {
                    TempData["WarningMessage"] = LockedFieldWarning;
                    return returnPhase0
                        ? RedirectToAction(nameof(Roadmap), new { revealPhase = "phase0" })
                        : RedirectToAction(nameof(MyDigitalTwin));
                }
            }

            await PrepareCreateViewDataAsync();
            var model = string.IsNullOrWhiteSpace(editStudentId)
                ? NewCreateModel(user)
                : await BuildEditModelAsync(user, editStudentId, field, returnPhase0);

            ViewBag.IsPhase0Edit = returnPhase0;
            ViewBag.IsTwinEdit = !string.IsNullOrWhiteSpace(editStudentId);
            ViewBag.EditField = field ?? "";
            ViewBag.LockedFieldWarning = LockedFieldWarning;
            return View(model);
        }

        [HttpPost]
        public async Task<IActionResult> Create(StudentInputModel model)
        {
            var user = await GetAuthenticatedUserAsync();
            if (user == null)
            {
                return RedirectToAction("Login", "Auth", new { returnUrl = Url.Action("Create", "Student") });
            }

            model.FullName = string.IsNullOrWhiteSpace(model.FullName) ? user.FullName ?? user.Email : model.FullName.Trim();
            model.Email = user.Email;
            model.University = "October 6th University";
            ModelState.Remove(nameof(model.Email));
            ModelState.Remove(nameof(model.University));
            SanitizeBlockedCountryFields(model);

            if (!string.IsNullOrWhiteSpace(model.EditStudentId))
            {
                if (!string.IsNullOrWhiteSpace(model.EditField) && LockedRoadmapFields.Contains(model.EditField))
                {
                    TempData["WarningMessage"] = LockedFieldWarning;
                    return model.ReturnToPhase0
                        ? RedirectToAction(nameof(Roadmap), new { revealPhase = "phase0" })
                        : RedirectToAction(nameof(MyDigitalTwin));
                }

                ModelState.Clear();
                ValidateSafePersonalEdit(model);
                if (!ModelState.IsValid)
                {
                    await PrepareCreateViewDataAsync();
                    ViewBag.IsPhase0Edit = model.ReturnToPhase0;
                    ViewBag.IsTwinEdit = true;
                    ViewBag.EditField = model.EditField ?? "";
                    ViewBag.LockedFieldWarning = LockedFieldWarning;
                    return View(model);
                }

                var editPhoto = await ResolvePhotoAsync(model);
                model.StudentPhotoDataUrl = editPhoto.DataUrl;
                model.StudentPhotoFileName = editPhoto.FileName;
                model.StudentPhotoContentType = editPhoto.ContentType;

                try
                {
                    await _service.UpdatePersonalAsync(SafePersonalPayload(model, editPhoto));
                    TempData["SuccessMessage"] = "Your safe personal details were updated.";
                    return model.ReturnToPhase0
                        ? RedirectToAction(nameof(Roadmap), new { revealPhase = "phase0" })
                        : RedirectToAction(nameof(MyDigitalTwin));
                }
                catch (Exception ex)
                {
                    ModelState.AddModelError(string.Empty, $"Could not update your details. {CleanErrorMessage(ex.Message)}");
                    await PrepareCreateViewDataAsync();
                    ViewBag.IsPhase0Edit = model.ReturnToPhase0;
                    ViewBag.IsTwinEdit = true;
                    ViewBag.EditField = model.EditField ?? "";
                    ViewBag.LockedFieldWarning = LockedFieldWarning;
                    return View(model);
                }
            }

            ValidateDynamicRules(model);

            if (!ModelState.IsValid)
            {
                await PrepareCreateViewDataAsync();
                ViewBag.IsPhase0Edit = model.ReturnToPhase0;
                ViewBag.IsTwinEdit = !string.IsNullOrWhiteSpace(model.EditStudentId);
                ViewBag.EditField = model.EditField ?? "";
                ViewBag.LockedFieldWarning = LockedFieldWarning;
                return View(model);
            }

            var photo = await ResolvePhotoAsync(model);
            model.StudentPhotoDataUrl = photo.DataUrl;
            model.StudentPhotoFileName = photo.FileName;
            model.StudentPhotoContentType = photo.ContentType;

            var technicalSkills = model.SelectedTechnicalSkills.ToList();
            var softSkills = MeaningfulSelections(model.SoftSkills).ToList();
            var languageLevelMap = MeaningfulSelections(model.Languages).ToDictionary(
                language => language,
                language => model.LanguageLevelsByLanguage.TryGetValue(language, out var level) ? level : "",
                StringComparer.OrdinalIgnoreCase
            );
            var languageSummaries = languageLevelMap
                .Where(pair => !string.IsNullOrWhiteSpace(pair.Value))
                .Select(pair => $"{pair.Key} ({pair.Value})")
                .ToList();
            var preferredJobRoles = MeaningfulSelections(model.PreferredJobRoles).ToList();
            var interestsAndHobbies = MeaningfulSelections(model.InterestsAndHobbies).ToList();
            var dailyHours = model.DailyLearningHours!.Value;
            var daysPerWeek = model.DaysPerWeek!.Value;

            var avatarPayload = new
            {
                student_photo = new
                {
                    data_url = photo.DataUrl,
                    file_name = photo.FileName,
                    content_type = photo.ContentType
                },
                gender = model.Gender,
                height_cm = model.HeightCm,
                weight_kg = model.WeightKg,
                hair_style = model.HairStyle,
                hair_color = model.HairColor,
                eye_color = model.EyeColor,
                skin_tone = model.SkinTone
            };

            var appearance = new
            {
                gender = NormalizeGender(model.Gender),
                hairColor = NormalizeHairColor(model.HairColor),
                hairStyle = NormalizeHairStyle(model.HairStyle),
                height = NormalizeAvatarHeight(model.HeightCm),
                bodyType = NormalizeBodyType(model.HeightCm, model.WeightKg),
                skinTone = NormalizeSkinTone(model.SkinTone),
                eyeColor = model.EyeColor
            };

            var internships = string.Equals(model.InternshipExperience, "Yes", StringComparison.OrdinalIgnoreCase)
                ? new List<string> { "Internship Experience" }
                : new List<string> { "None" };
            var volunteerWork = string.Equals(model.Volunteering, "Yes", StringComparison.OrdinalIgnoreCase)
                ? new List<string> { "Volunteering Experience" }
                : new List<string> { "None" };

            var payload = new
            {
                full_name = model.FullName,
                email = user.Email,
                date_of_birth = model.DateOfBirth?.ToString("yyyy-MM-dd"),
                age = CalculateAge(model.DateOfBirth),
                place_of_birth = model.PlaceOfBirth,
                current_residence = model.CurrentResidence,
                current_residence_code = model.CurrentResidenceCode,
                nationality = model.Nationality,
                nationality_code = model.NationalityCode,
                phone = model.PhoneNumber,
                phone_number = model.PhoneNumber,
                phone_country_iso = model.PhoneCountryIso,
                phone_country_dial_code = model.PhoneCountryDialCode,
                address = model.Address,
                city_governorate = model.CityGovernorate,
                country = model.Country,
                country_code = model.CountryCode,
                university = "October 6th University",
                department = model.Department,
                academic_year = model.AcademicYear,
                academic_level = model.AcademicYear,
                graduation_year = model.GradYear,
                grad_year = model.GradYear,
                gpa = Math.Round(model.GPA!.Value, 2),

                student_photo = avatarPayload.student_photo,
                avatar_payload = avatarPayload,
                avatar_data = avatarPayload,
                appearance,
                gender = model.Gender,
                height_cm = model.HeightCm,
                weight_kg = model.WeightKg,
                hair_style = model.HairStyle,
                hair_color = model.HairColor,
                eye_color = model.EyeColor,
                skin_tone = model.SkinTone,

                completed_courses = model.CompletedCourses,
                core_subjects_missing = new List<string>(),
                favorite_subjects = model.FavoriteSubjects,
                attendance_level = model.AttendanceLevel,

                technical_skills = technicalSkills,
                soft_skills = softSkills,
                languages = model.Languages,
                language_levels = languageSummaries,
                language_level_map = languageLevelMap,

                certifications = model.Certifications,
                preferred_learning_platforms = model.PreferredLearningPlatforms,
                external_courses = model.PreferredLearningPlatforms,
                learning_style = model.LearningStyle,
                learning_speed = model.LearningSpeed,

                desired_career_path = model.DesiredCareerPath,
                preferred_track = model.DesiredCareerPath,
                preferred_job_roles = preferredJobRoles,
                desired_job_role = preferredJobRoles.FirstOrDefault() ?? model.DesiredCareerPath,
                preferred_work_type = model.PreferredWorkType,
                work_type = model.PreferredWorkType,
                preferred_location = model.PreferredLocation,
                preferred_company_type = model.PreferredCompanyType,

                projects = model.Projects,
                internship_experience = model.InternshipExperience,
                internships,
                volunteering = model.Volunteering,
                volunteer_work = volunteerWork,
                work_experience_level = model.WorkExperienceLevel,

                interests = interestsAndHobbies,
                interests_and_hobbies = interestsAndHobbies,
                hobbies = new List<string>(),
                problem_solving_preference = model.ProblemSolvingPreference,
                teamwork_or_solo = model.ProblemSolvingPreference,
                creativity_level = model.CreativityLevel,
                enjoy_creativity = string.Equals(model.CreativityLevel, "High", StringComparison.OrdinalIgnoreCase),
                goal_6_months = model.Goal6Months,
                goal_2_years = model.Goal2Years,

                daily_learning_hours = dailyHours,
                daily_hours = dailyHours,
                weekly_days = daysPerWeek
            };

            try
            {
                var result = await _service.CreateDigitalTwinAsync(payload);
                var studentId = result.GetProperty("student_id").GetString();
                TempData["TwinJustCreated"] = "true";
                if (model.ReturnToPhase0)
                {
                    return RedirectToAction(nameof(Roadmap), new { revealPhase = "phase0" });
                }

                return RedirectToAction(nameof(MyDigitalTwin));
            }
            catch (Exception ex)
            {
                ModelState.AddModelError(string.Empty, $"Could not generate your Digital Twin. {CleanErrorMessage(ex.Message)}");
                await PrepareCreateViewDataAsync();
                ViewBag.IsPhase0Edit = model.ReturnToPhase0;
                ViewBag.IsTwinEdit = !string.IsNullOrWhiteSpace(model.EditStudentId);
                ViewBag.EditField = model.EditField ?? "";
                return View(model);
            }
        }

        [HttpGet]
        public async Task<IActionResult> Pdf(string file)
        {
            if (!await IsAuthenticatedAsync())
            {
                return Unauthorized("Login is required before downloading the PDF report.");
            }

            try
            {
                var bytes = await _service.GetCurrentPdfAsync();
                Response.Headers["Cache-Control"] = "no-store";
                var safeFile = string.IsNullOrWhiteSpace(file) ? "digital_twin_report.pdf" : System.IO.Path.GetFileName(file);
                return File(bytes, "application/pdf", safeFile, enableRangeProcessing: true);
            }
            catch (Exception ex)
            {
                return StatusCode(502, $"PDF export failed. {CleanErrorMessage(ex.Message)}");
            }
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> DeleteMyDigitalTwin()
        {
            if (!await IsAuthenticatedAsync())
            {
                return RedirectToAction("Login", "Auth");
            }

            await _service.DeleteAccountAsync();
            ClearAuthCookies();
            const string clearPage = """
                <!doctype html>
                <html lang="en">
                <head><meta charset="utf-8"><title>Deleted</title></head>
                <body>
                <script>
                    try {
                        localStorage.clear();
                        sessionStorage.clear();
                    } catch (error) {}
                    window.location.replace('/Auth/Login');
                </script>
                <p>Your account and Digital Twin data were permanently deleted. Redirecting to Login/Register...</p>
                </body>
                </html>
                """;
            return Content(clearPage, "text/html", Encoding.UTF8);
        }

        private static StudentInputModel NewCreateModel(AuthUserDto user) => new()
        {
            FullName = user.FullName ?? user.Email,
            Email = user.Email,
            University = "October 6th University",
            Country = "Egypt",
            CountryCode = "EG",
            CurrentResidence = "Egypt",
            CurrentResidenceCode = "EG",
            Nationality = "Egypt",
            NationalityCode = "EG",
            PhoneCountryIso = "EG",
            PhoneCountryDialCode = "+20"
        };

        private async Task<StudentInputModel> BuildEditModelAsync(
            AuthUserDto user,
            string editStudentId,
            string? field,
            bool returnPhase0)
        {
            var model = NewCreateModel(user);
            model.EditStudentId = editStudentId;
            model.EditField = field;
            model.ReturnToPhase0 = returnPhase0;

            try
            {
                var profile = await _service.GetProfileAsync(editStudentId);
                if (profile.TryGetProperty("input_summary", out var input) && input.ValueKind == JsonValueKind.Object)
                {
                    model = MapInputSummaryToModel(input, model);
                    model.EditStudentId = editStudentId;
                    model.EditField = field;
                    model.ReturnToPhase0 = returnPhase0;
                }
            }
            catch
            {
                // If the saved profile cannot be loaded, keep the authenticated identity fields instead of failing the page.
            }

            model.FullName = string.IsNullOrWhiteSpace(model.FullName) ? user.FullName ?? user.Email : model.FullName;
            model.Email = user.Email;
            model.University = "October 6th University";
            return model;
        }

        private static object SafePersonalPayload(
            StudentInputModel model,
            (string? DataUrl, string? FileName, string? ContentType) photo)
        {
            var avatarPayload = new
            {
                student_photo = new
                {
                    data_url = photo.DataUrl,
                    file_name = photo.FileName,
                    content_type = photo.ContentType
                },
                gender = model.Gender,
                height_cm = model.HeightCm,
                weight_kg = model.WeightKg,
                hair_style = model.HairStyle,
                hair_color = model.HairColor,
                eye_color = model.EyeColor,
                skin_tone = model.SkinTone
            };

            var appearance = new
            {
                gender = NormalizeGender(model.Gender),
                hairColor = NormalizeHairColor(model.HairColor),
                hairStyle = NormalizeHairStyle(model.HairStyle),
                height = NormalizeAvatarHeight(model.HeightCm),
                bodyType = NormalizeBodyType(model.HeightCm, model.WeightKg),
                skinTone = NormalizeSkinTone(model.SkinTone),
                eyeColor = model.EyeColor
            };

            return new
            {
                full_name = model.FullName,
                current_residence = model.CurrentResidence,
                current_residence_code = model.CurrentResidenceCode,
                date_of_birth = model.DateOfBirth?.ToString("yyyy-MM-dd"),
                age = CalculateAge(model.DateOfBirth),
                place_of_birth = model.PlaceOfBirth,
                nationality = model.Nationality,
                nationality_code = model.NationalityCode,
                phone = model.PhoneNumber,
                phone_number = model.PhoneNumber,
                phone_country_iso = model.PhoneCountryIso,
                phone_country_dial_code = model.PhoneCountryDialCode,
                address = model.Address,
                city_governorate = model.CityGovernorate,
                country = model.Country,
                country_code = model.CountryCode,
                student_photo = avatarPayload.student_photo,
                avatar_payload = avatarPayload,
                avatar_data = avatarPayload,
                appearance,
                gender = model.Gender,
                height_cm = model.HeightCm,
                weight_kg = model.WeightKg,
                hair_style = model.HairStyle,
                hair_color = model.HairColor,
                eye_color = model.EyeColor,
                skin_tone = model.SkinTone
            };
        }

        private void ValidateSafePersonalEdit(StudentInputModel model)
        {
            RequireSafeText(model.FullName, nameof(model.FullName), "Full Name is required.");
            RequireSafeText(model.CurrentResidence, nameof(model.CurrentResidence), "Current Residence is required.");
            RequireSafeText(model.PlaceOfBirth, nameof(model.PlaceOfBirth), "Place of Birth is required.");
            RequireSafeText(model.Nationality, nameof(model.Nationality), "Nationality is required.");
            RequireSafeText(model.PhoneNumber, nameof(model.PhoneNumber), "Phone Number is required.");
            RequireSafeText(model.Address, nameof(model.Address), "Address is required.");
            RequireSafeText(model.CityGovernorate, nameof(model.CityGovernorate), "City / Governorate is required.");
            RequireSafeText(model.Country, nameof(model.Country), "Country is required.");
            ValidateBlockedCountryFields(model);

            if (!model.DateOfBirth.HasValue)
            {
                ModelState.AddModelError(nameof(model.DateOfBirth), "Date of Birth is required.");
            }
            else if (model.DateOfBirth.Value.Date >= DateTime.Today)
            {
                ModelState.AddModelError(nameof(model.DateOfBirth), "Date of Birth must be in the past.");
            }

            if (!IsValidPhoneNumber(model.PhoneNumber))
            {
                ModelState.AddModelError(nameof(model.PhoneNumber), "Enter a valid phone number with country code.");
            }

            if (model.StudentPhoto != null && !model.StudentPhoto.ContentType.StartsWith("image/", StringComparison.OrdinalIgnoreCase))
            {
                ModelState.AddModelError(nameof(model.StudentPhoto), "Student Photo must be an image file.");
            }

            if (model.HeightCm.HasValue && model.HeightCm <= 0)
            {
                ModelState.AddModelError(nameof(model.HeightCm), "Height must be greater than 0.");
            }
            else if (model.HeightCm is < 80 or > 230)
            {
                ModelState.AddModelError(nameof(model.HeightCm), "Height (cm) must be between 80 and 230.");
            }

            if (model.WeightKg.HasValue && model.WeightKg <= 0)
            {
                ModelState.AddModelError(nameof(model.WeightKg), "Weight must be greater than 0.");
            }
        }

        private void RequireSafeText(string? value, string field, string message)
        {
            if (string.IsNullOrWhiteSpace(value))
            {
                ModelState.AddModelError(field, message);
            }
        }

        private static StudentInputModel MapInputSummaryToModel(JsonElement input, StudentInputModel model)
        {
            model.DateOfBirth = JsonDate(input, "date_of_birth");
            model.PlaceOfBirth = JsonString(input, "place_of_birth");
            model.CurrentResidence = JsonString(input, "current_residence");
            model.CurrentResidenceCode = JsonString(input, "current_residence_code");
            model.Nationality = JsonString(input, "nationality");
            model.NationalityCode = JsonString(input, "nationality_code");
            model.PhoneNumber = JsonString(input, "phone_number") ?? JsonString(input, "phone");
            model.PhoneCountryIso = JsonString(input, "phone_country_iso");
            model.PhoneCountryDialCode = JsonString(input, "phone_country_dial_code");
            model.Address = JsonString(input, "address");
            model.CityGovernorate = JsonString(input, "city_governorate");
            model.Country = JsonString(input, "country") ?? "Egypt";
            model.CountryCode = JsonString(input, "country_code");
            model.FullName = JsonString(input, "full_name") ?? model.FullName;
            SanitizeBlockedCountryFields(model);

            model.Department = JsonString(input, "department");
            model.AcademicYear = JsonString(input, "academic_year") ?? JsonString(input, "academic_level");
            model.GradYear = JsonInt(input, "grad_year") ?? JsonInt(input, "graduation_year");
            model.GPA = JsonDouble(input, "gpa");

            model.StudentPhotoDataUrl = JsonNestedString(input, "student_photo", "data_url")
                ?? JsonNestedString(input, "avatar_payload", "student_photo", "data_url");
            model.StudentPhotoFileName = JsonNestedString(input, "student_photo", "file_name")
                ?? JsonNestedString(input, "avatar_payload", "student_photo", "file_name");
            model.StudentPhotoContentType = JsonNestedString(input, "student_photo", "content_type")
                ?? JsonNestedString(input, "avatar_payload", "student_photo", "content_type");
            model.Gender = JsonString(input, "gender") ?? JsonNestedString(input, "avatar_payload", "gender");
            model.HeightCm = JsonDouble(input, "height_cm") ?? JsonNestedDouble(input, "avatar_payload", "height_cm") ?? MetersToCm(JsonDouble(input, "height_meters") ?? JsonNestedDouble(input, "avatar_payload", "height_meters"));
            model.WeightKg = JsonDouble(input, "weight_kg") ?? JsonNestedDouble(input, "avatar_payload", "weight_kg");
            model.HairStyle = JsonString(input, "hair_style") ?? JsonNestedString(input, "avatar_payload", "hair_style");
            model.HairColor = JsonString(input, "hair_color") ?? JsonNestedString(input, "avatar_payload", "hair_color");
            model.EyeColor = JsonString(input, "eye_color") ?? JsonNestedString(input, "avatar_payload", "eye_color");
            model.SkinTone = JsonString(input, "skin_tone") ?? JsonNestedString(input, "avatar_payload", "skin_tone");

            model.CompletedCourses = JsonStringList(input, "completed_courses");
            model.FavoriteSubjects = JsonStringList(input, "favorite_subjects");
            model.AttendanceLevel = JsonString(input, "attendance_level");

            if (TryGetObject(input, out var groups, "technical_skill_groups"))
            {
                model.ProgrammingLanguages = JsonStringList(groups, "programming_languages")
                    .Concat(JsonStringList(groups, "frontend_technologies"))
                    .Concat(JsonStringList(groups, "backend_apis"))
                    .Concat(JsonStringList(groups, "databases"))
                    .Concat(JsonStringList(groups, "data_science_ai"))
                    .Concat(JsonStringList(groups, "cloud_devops"))
                    .Concat(JsonStringList(groups, "other_technologies"))
                    .Distinct(StringComparer.OrdinalIgnoreCase)
                    .ToList();
            }
            else
            {
                model.ProgrammingLanguages = JsonStringList(input, "technical_skills");
            }

            model.SoftSkills = JsonStringList(input, "soft_skills");
            model.Languages = JsonStringList(input, "languages");
            model.LanguageLevelsByLanguage = JsonStringDictionary(input, "language_level_map");
            model.Certifications = JsonStringList(input, "certifications");
            model.PreferredLearningPlatforms = JsonStringList(input, "preferred_learning_platforms");
            model.LearningStyle = JsonString(input, "learning_style");
            model.LearningSpeed = JsonString(input, "learning_speed");

            model.DesiredCareerPath = JsonString(input, "desired_career_path") ?? JsonString(input, "preferred_track");
            model.PreferredJobRoles = JsonStringList(input, "preferred_job_roles");
            model.PreferredWorkType = JsonString(input, "preferred_work_type") ?? JsonString(input, "work_type");
            model.PreferredLocation = JsonString(input, "preferred_location");
            model.PreferredCompanyType = JsonString(input, "preferred_company_type");

            model.Projects = JsonStringList(input, "projects");
            model.InternshipExperience = JsonString(input, "internship_experience");
            model.Volunteering = JsonString(input, "volunteering");
            model.WorkExperienceLevel = JsonString(input, "work_experience_level");

            model.InterestsAndHobbies = JsonStringList(input, "interests_and_hobbies");
            if (!model.InterestsAndHobbies.Any())
            {
                model.InterestsAndHobbies = JsonStringList(input, "interests")
                    .Concat(JsonStringList(input, "hobbies"))
                    .Distinct(StringComparer.OrdinalIgnoreCase)
                    .ToList();
            }
            model.Interests = model.InterestsAndHobbies;
            model.Hobbies = new List<string>();
            model.ProblemSolvingPreference = JsonString(input, "problem_solving_preference") ?? JsonString(input, "teamwork_or_solo");
            model.CreativityLevel = JsonString(input, "creativity_level");
            model.Goal6Months = JsonString(input, "goal_6_months");
            model.Goal2Years = JsonString(input, "goal_2_years");
            model.DailyLearningHours = JsonInt(input, "daily_learning_hours") ?? JsonInt(input, "daily_hours");
            model.DaysPerWeek = JsonInt(input, "weekly_days");

            return model;
        }

        private static bool TryGetObject(JsonElement source, out JsonElement value, params string[] path)
        {
            value = source;
            foreach (var name in path)
            {
                if (value.ValueKind != JsonValueKind.Object || !value.TryGetProperty(name, out value))
                {
                    return false;
                }
            }

            return value.ValueKind == JsonValueKind.Object;
        }

        private static string? JsonString(JsonElement source, string name)
        {
            if (!source.TryGetProperty(name, out var value))
            {
                return null;
            }

            return value.ValueKind switch
            {
                JsonValueKind.String => string.IsNullOrWhiteSpace(value.GetString()) ? null : value.GetString(),
                JsonValueKind.Number => value.ToString(),
                JsonValueKind.True => "Yes",
                JsonValueKind.False => "No",
                _ => null
            };
        }

        private static string? JsonNestedString(JsonElement source, params string[] path)
        {
            var value = source;
            foreach (var name in path)
            {
                if (value.ValueKind != JsonValueKind.Object || !value.TryGetProperty(name, out value))
                {
                    return null;
                }
            }

            return value.ValueKind == JsonValueKind.String ? value.GetString() : value.ToString();
        }

        private static int? JsonInt(JsonElement source, params string[] names)
        {
            var found = names.FirstOrDefault(name => source.ValueKind == JsonValueKind.Object && source.TryGetProperty(name, out _));
            if (found == null || !source.TryGetProperty(found, out var value))
            {
                return null;
            }

            if (value.ValueKind == JsonValueKind.Number && value.TryGetInt32(out var number))
            {
                return number;
            }

            return int.TryParse(value.ToString(), out number) ? number : null;
        }

        private static double? JsonDouble(JsonElement source, string name)
        {
            if (!source.TryGetProperty(name, out var value))
            {
                return null;
            }

            if (value.ValueKind == JsonValueKind.Number && value.TryGetDouble(out var number))
            {
                return number;
            }

            return double.TryParse(value.ToString(), out number) ? number : null;
        }

        private static double? JsonNestedDouble(JsonElement source, params string[] path)
        {
            var text = JsonNestedString(source, path);
            return double.TryParse(text, out var number) ? number : null;
        }

        private static DateTime? JsonDate(JsonElement source, string name)
        {
            var text = JsonString(source, name);
            return DateTime.TryParse(text, out var date) ? date.Date : null;
        }

        private static JsonElement JsonElementArray(JsonElement source, params string[] names)
        {
            foreach (var name in names)
            {
                if (source.ValueKind == JsonValueKind.Object
                    && source.TryGetProperty(name, out var value)
                    && value.ValueKind == JsonValueKind.Array)
                {
                    return value.Clone();
                }
            }

            return JsonSerializer.Deserialize<JsonElement>("[]");
        }

        private static List<string> JsonStringList(JsonElement source, params string[] names)
        {
            JsonElement value = default;
            var found = false;
            foreach (var name in names)
            {
                if (source.ValueKind == JsonValueKind.Object && source.TryGetProperty(name, out value))
                {
                    found = true;
                    break;
                }
            }

            if (!found)
            {
                return new List<string>();
            }

            if (value.ValueKind == JsonValueKind.Array)
            {
                return value.EnumerateArray()
                    .Select(item => item.ValueKind == JsonValueKind.String ? item.GetString() : item.ToString())
                    .Where(item => !string.IsNullOrWhiteSpace(item))
                    .Select(item => item!.Trim())
                    .Distinct(StringComparer.OrdinalIgnoreCase)
                    .ToList();
            }

            var text = value.ValueKind == JsonValueKind.String ? value.GetString() : value.ToString();
            return string.IsNullOrWhiteSpace(text)
                ? new List<string>()
                : text.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries).ToList();
        }

        private static Dictionary<string, string> JsonStringDictionary(JsonElement source, string name)
        {
            if (!source.TryGetProperty(name, out var value) || value.ValueKind != JsonValueKind.Object)
            {
                return new Dictionary<string, string>();
            }

            return value.EnumerateObject()
                .Where(prop => prop.Value.ValueKind == JsonValueKind.String && !string.IsNullOrWhiteSpace(prop.Value.GetString()))
                .ToDictionary(prop => prop.Name, prop => prop.Value.GetString()!, StringComparer.OrdinalIgnoreCase);
        }

        private async Task PrepareCreateViewDataAsync()
        {
            ViewBag.FormOptions = await LoadFormOptionsAsync();
            ViewBag.PreferredRolesByCareerPath = PreferredRolesByCareerPath.ToDictionary(
                pair => pair.Key,
                pair => pair.Value.ToList(),
                StringComparer.OrdinalIgnoreCase
            );
            ViewBag.Goals6MonthsByCareerPath = Goals6MonthsByCareerPath.ToDictionary(
                pair => pair.Key,
                pair => pair.Value.ToList(),
                StringComparer.OrdinalIgnoreCase
            );
            ViewBag.Goals2YearsByCareerPath = Goals2YearsByCareerPath.ToDictionary(
                pair => pair.Key,
                pair => pair.Value.ToList(),
                StringComparer.OrdinalIgnoreCase
            );
        }

        private async Task<Dictionary<string, List<string>>> LoadFormOptionsAsync()
        {
            var options = BuildFallbackFormOptions();

            try
            {
                var apiOptions = await _service.GetInputOptionsAsync();
                MergeJsonArray(options, apiOptions, "course_titles");
                MergeJsonArray(options, apiOptions, "certifications");
                MergeJsonArray(options, apiOptions, "technical_skills");
                MergeJsonArray(options, apiOptions, "job_roles");
                MergeJsonArray(options, apiOptions, "project_types");
                MergeJsonArray(options, apiOptions, "industries");
                MergeJsonArray(options, apiOptions, "hobbies");
            }
            catch
            {
                // The form remains usable with local fallback options if the API is not running yet.
            }

            options["departments"] = new List<string> { "Computer Science", "Artificial Intelligence", "Network", "Information System" };
            options["academic_years"] = new List<string> { "Year 1", "Year 2", "Year 3", "Year 4" };
            options["graduation_years"] = Enumerable.Range(2026, 15).Select(year => year.ToString()).ToList();
            options["career_paths"] = PreferredRolesByCareerPath.Keys.ToList();
            options["goal_6_months"] = Goals6MonthsByCareerPath.Values.SelectMany(goal => goal).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
            options["goal_2_years"] = Goals2YearsByCareerPath.Values.SelectMany(goal => goal).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
            options["work_types"] = new List<string> { "Remote", "On-site", "Hybrid", "No Preference" };
            options["locations"] = new List<string>
            {
                "Cairo",
                "Giza",
                "Alexandria",
                "Mansoura",
                "Tanta",
                "Zagazig",
                "Ismailia",
                "Port Said",
                "Suez",
                "Asyut",
                "No Preference"
            };
            options["company_types"] = new List<string> { "Startup", "Corporate", "Government", "Freelance", "No Preference" };
            options["learning_platforms"] = new List<string> { "Coursera", "Udemy", "edX", "MIT OpenCourseWare", "Kaggle", "YouTube", "None" };
            options["learning_styles"] = new List<string> { "Visual", "Reading", "Practice-based", "Video-based", "Project-based" };
            options["learning_speeds"] = new List<string> { "Slow", "Normal", "Fast" };
            options["technical_skills"] = NormalizeTechnicalSkillOptions(options["technical_skills"]);

            foreach (var key in options.Keys.ToList())
            {
                options[key] = options[key]
                    .Where(value => !IsBlockedCountryValue(value))
                    .ToList();
            }

            return options;
        }

        private static Dictionary<string, List<string>> BuildFallbackFormOptions() => new()
        {
            ["course_titles"] = new List<string>
            {
                "Intro. to Computers",
                "Programming",
                "Object-Oriented Programming",
                "Data Structures",
                "Database Systems",
                "Operating Systems",
                "Computer Networks",
                "Software Development",
                "Web Application Development",
                "Machine Learning",
                "Cloud Computing",
                "Information Security",
                "Business Intelligence"
            },
            ["certifications"] = new List<string>
            {
                "AWS Cloud Practitioner",
                "Cisco CCNA",
                "Google Data Analytics",
                "Azure Fundamentals",
                "Meta Front-End Developer",
                "None"
            },
            ["job_roles"] = PreferredRolesByCareerPath.Values.SelectMany(role => role).Distinct(StringComparer.OrdinalIgnoreCase).ToList(),
            ["technical_skills"] = new List<string>
            {
                "C",
                "C#",
                "C++",
                "Java",
                "Python",
                "JavaScript",
                "TypeScript",
                "PHP",
                "Ruby",
                "Go",
                "Swift",
                "Kotlin",
                "Dart",
                "R",
                "SQL",
                "HTML",
                "CSS",
                "React",
                "Git / GitHub",
                "REST APIs",
                "Databases",
                "Authentication",
                "Linux Basics",
                "Cloud Computing Fundamentals",
                "Data Cleaning",
                "Data Visualization",
                "Networking Fundamentals",
                "Cybersecurity Fundamentals",
                "Figma",
                "Unity Basics",
                "Unreal Engine Basics"
            },
            ["project_types"] = new List<string>
            {
                "Web Application",
                "Mobile Application",
                "AI / ML Model",
                "Data Analysis Dashboard",
                "API Service",
                "Recommendation System",
                "Graduation Project",
                "None"
            },
            ["industries"] = new List<string>
            {
                "AI Products",
                "Cloud Services",
                "Cybersecurity",
                "E-commerce",
                "Education",
                "Enterprise Software",
                "FinTech",
                "Gaming",
                "Government Tech",
                "HealthTech",
                "Telecom"
            },
            ["hobbies"] = new List<string>
            {
                "Coding",
                "Chess",
                "Reading",
                "Gaming",
                "Design",
                "Robotics",
                "Teaching",
                "Content Creation",
                "None"
            },
            ["goal_6_months"] = Goals6MonthsByCareerPath.Values.SelectMany(goal => goal).Distinct(StringComparer.OrdinalIgnoreCase).ToList(),
            ["goal_2_years"] = Goals2YearsByCareerPath.Values.SelectMany(goal => goal).Distinct(StringComparer.OrdinalIgnoreCase).ToList()
        };

        private static List<string> NormalizeTechnicalSkillOptions(IEnumerable<string> values)
        {
            var skills = values
                .Where(value => !string.IsNullOrWhiteSpace(value))
                .SelectMany(SplitCombinedSkillOption)
                .Where(value => !string.Equals(value, "None", StringComparison.OrdinalIgnoreCase))
                .Distinct(StringComparer.OrdinalIgnoreCase)
                .OrderBy(value => value, StringComparer.OrdinalIgnoreCase)
                .ToList();

            skills.Insert(0, "None");
            return skills;
        }

        private static IEnumerable<string> SplitCombinedSkillOption(string value)
        {
            var text = value.Trim();
            if (text.Contains(" or ", StringComparison.OrdinalIgnoreCase))
            {
                return text.Split(" or ", StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            }

            return new[] { text };
        }

        private static void MergeJsonArray(Dictionary<string, List<string>> options, JsonElement source, string key)
        {
            if (!source.TryGetProperty(key, out var array) || array.ValueKind != JsonValueKind.Array)
            {
                return;
            }

            var values = array
                .EnumerateArray()
                .Where(item => item.ValueKind == JsonValueKind.String)
                .Select(item => item.GetString())
                .Where(value => !string.IsNullOrWhiteSpace(value))
                .Select(value => value!.Trim())
                .Distinct(StringComparer.OrdinalIgnoreCase)
                .ToList();

            if (values.Any())
            {
                options[key] = values;
            }
        }

        private static async Task<(string? DataUrl, string? FileName, string? ContentType)> ResolvePhotoAsync(StudentInputModel model)
        {
            if (model.StudentPhoto != null && model.StudentPhoto.Length > 0)
            {
                await using var stream = new MemoryStream();
                await model.StudentPhoto.CopyToAsync(stream);
                var contentType = string.IsNullOrWhiteSpace(model.StudentPhoto.ContentType)
                    ? "image/png"
                    : model.StudentPhoto.ContentType;
                return (
                    $"data:{contentType};base64,{Convert.ToBase64String(stream.ToArray())}",
                    model.StudentPhoto.FileName,
                    contentType
                );
            }

            return (model.StudentPhotoDataUrl, model.StudentPhotoFileName, model.StudentPhotoContentType);
        }

        private static IEnumerable<string> MeaningfulSelections(IEnumerable<string>? values) =>
            values?
                .Where(value => !string.IsNullOrWhiteSpace(value))
                .Select(value => value.Trim())
                .Where(value => !string.Equals(value, "None", StringComparison.OrdinalIgnoreCase))
            ?? Enumerable.Empty<string>();

        private void ValidateDynamicRules(StudentInputModel model)
        {
            ValidateBlockedCountryFields(model);

            var selectedRoles = MeaningfulSelections(model.PreferredJobRoles).ToList();
            var allowedRoles = RolesForCareerPath(model.DesiredCareerPath).ToHashSet(StringComparer.OrdinalIgnoreCase);
            if (selectedRoles.Count != 1)
            {
                ModelState.AddModelError(nameof(model.PreferredJobRoles), "Select exactly one Direction.");
            }
            if (selectedRoles.Any() && allowedRoles.Any() && selectedRoles.Any(role => !allowedRoles.Contains(role)))
            {
                ModelState.AddModelError(nameof(model.PreferredJobRoles), "Direction must match the selected Career.");
            }

            var allowed6MonthGoals = GoalsForCareerPath(model.DesiredCareerPath, Goals6MonthsByCareerPath).ToHashSet(StringComparer.OrdinalIgnoreCase);
            if (!string.IsNullOrWhiteSpace(model.Goal6Months) && allowed6MonthGoals.Any() && !allowed6MonthGoals.Contains(model.Goal6Months))
            {
                ModelState.AddModelError(nameof(model.Goal6Months), "6-Month Goal must match the selected Career.");
            }

            var allowed2YearGoals = GoalsForCareerPath(model.DesiredCareerPath, Goals2YearsByCareerPath).ToHashSet(StringComparer.OrdinalIgnoreCase);
            if (!string.IsNullOrWhiteSpace(model.Goal2Years) && allowed2YearGoals.Any() && !allowed2YearGoals.Contains(model.Goal2Years))
            {
                ModelState.AddModelError(nameof(model.Goal2Years), "2-Year Goal must match the selected Career.");
            }

            foreach (var language in MeaningfulSelections(model.Languages))
            {
                if (!model.LanguageLevelsByLanguage.TryGetValue(language, out var level) || string.IsNullOrWhiteSpace(level))
                {
                    ModelState.AddModelError(nameof(model.LanguageLevelsByLanguage), $"Select a language level for {language}.");
                }
            }

            if (!IsValidPhoneNumber(model.PhoneNumber))
            {
                ModelState.AddModelError(nameof(model.PhoneNumber), "Enter a valid phone number with country code.");
            }
        }

        private static bool IsBlockedCountryValue(string? value) =>
            string.Equals(value?.Trim(), "Israel", StringComparison.OrdinalIgnoreCase)
            || string.Equals(value?.Trim(), "IL", StringComparison.OrdinalIgnoreCase)
            || string.Equals(value?.Trim(), "+972", StringComparison.OrdinalIgnoreCase)
            || value?.Trim().StartsWith("+972", StringComparison.OrdinalIgnoreCase) == true;

        private static void SanitizeBlockedCountryFields(StudentInputModel model)
        {
            if (IsBlockedCountryValue(model.Country) || IsBlockedCountryValue(model.CountryCode))
            {
                model.Country = null;
                model.CountryCode = null;
            }
            if (IsBlockedCountryValue(model.CurrentResidence) || IsBlockedCountryValue(model.CurrentResidenceCode))
            {
                model.CurrentResidence = null;
                model.CurrentResidenceCode = null;
            }
            if (IsBlockedCountryValue(model.Nationality) || IsBlockedCountryValue(model.NationalityCode))
            {
                model.Nationality = null;
                model.NationalityCode = null;
            }
            if (IsBlockedCountryValue(model.PhoneCountryIso))
            {
                model.PhoneCountryIso = null;
                model.PhoneCountryDialCode = null;
            }
            if (IsBlockedCountryValue(model.PhoneCountryDialCode) || IsBlockedCountryValue(model.PhoneNumber))
            {
                model.PhoneCountryIso = null;
                model.PhoneCountryDialCode = null;
                model.PhoneNumber = null;
            }
            if (IsBlockedCountryValue(model.PreferredLocation))
            {
                model.PreferredLocation = null;
            }
        }

        private void ValidateBlockedCountryFields(StudentInputModel model)
        {
            if (IsBlockedCountryValue(model.Country) || IsBlockedCountryValue(model.CountryCode))
            {
                ModelState.AddModelError(nameof(model.Country), "Select another country.");
            }
            if (IsBlockedCountryValue(model.CurrentResidence) || IsBlockedCountryValue(model.CurrentResidenceCode))
            {
                ModelState.AddModelError(nameof(model.CurrentResidence), "Select another current residence.");
            }
            if (IsBlockedCountryValue(model.Nationality) || IsBlockedCountryValue(model.NationalityCode))
            {
                ModelState.AddModelError(nameof(model.Nationality), "Select another nationality.");
            }
            if (IsBlockedCountryValue(model.PhoneCountryIso))
            {
                ModelState.AddModelError(nameof(model.PhoneCountryIso), "Select another phone country code.");
            }
            if (IsBlockedCountryValue(model.PhoneCountryDialCode) || IsBlockedCountryValue(model.PhoneNumber))
            {
                ModelState.AddModelError(nameof(model.PhoneNumber), "Select another phone country code.");
            }
            if (IsBlockedCountryValue(model.PreferredLocation))
            {
                ModelState.AddModelError(nameof(model.PreferredLocation), "Select another preferred location.");
            }
        }

        private static IEnumerable<string> RolesForCareerPath(string? careerPath)
        {
            if (!string.IsNullOrWhiteSpace(careerPath)
                && PreferredRolesByCareerPath.TryGetValue(careerPath, out var roles))
            {
                return roles;
            }

            return PreferredRolesByCareerPath.Values.SelectMany(role => role).Distinct(StringComparer.OrdinalIgnoreCase);
        }

        private static IEnumerable<string> GoalsForCareerPath(string? careerPath, Dictionary<string, string[]> goalsByCareerPath)
        {
            if (!string.IsNullOrWhiteSpace(careerPath)
                && goalsByCareerPath.TryGetValue(careerPath, out var goals))
            {
                return goals;
            }

            return goalsByCareerPath.Values.SelectMany(goal => goal).Distinct(StringComparer.OrdinalIgnoreCase);
        }

        private static bool IsValidPhoneNumber(string? value)
        {
            if (string.IsNullOrWhiteSpace(value) || !value.Trim().StartsWith("+", StringComparison.Ordinal))
            {
                return false;
            }

            var digits = value.Trim()[1..];
            return digits.Length is >= 7 and <= 15 && digits.All(char.IsDigit) && digits[0] != '0';
        }

        private static int? CalculateAge(DateTime? dateOfBirth)
        {
            if (!dateOfBirth.HasValue)
            {
                return null;
            }

            var today = DateTime.Today;
            var age = today.Year - dateOfBirth.Value.Year;
            if (dateOfBirth.Value.Date > today.AddYears(-age))
            {
                age--;
            }
            return age >= 0 ? age : null;
        }

        private static double? MetersToCm(double? meters) =>
            meters.HasValue ? Math.Round(meters.Value * 100, 1) : null;

        private static string NormalizeGender(string? value) =>
            string.Equals(value, "Female", StringComparison.OrdinalIgnoreCase) ? "female" : "male";

        private static string NormalizeHairColor(string? value) =>
            value?.Trim().ToLowerInvariant() switch
            {
                "brown" => "brown",
                "blonde" => "blonde",
                "red" => "auburn",
                "gray" => "silver",
                "white" => "silver",
                "other" => "brown",
                _ => "black"
            };

        private static string NormalizeHairStyle(string? value) =>
            value?.Trim().ToLowerInvariant() switch
            {
                "long" => "long",
                "curly" => "curly",
                "wavy" => "long",
                "bald" => "buzz",
                "none" => "buzz",
                _ => "short"
            };

        private static string NormalizeSkinTone(string? value) =>
            value?.Trim().ToLowerInvariant() switch
            {
                "very light" => "light",
                "light" => "light",
                "olive" => "tan",
                "brown" => "tan",
                "dark" => "dark",
                _ => "medium"
            };

        private static string NormalizeAvatarHeight(double? heightCm)
        {
            if (!heightCm.HasValue)
            {
                return "medium";
            }

            return heightCm.Value < 160 ? "short" : heightCm.Value > 180 ? "tall" : "medium";
        }

        private static string NormalizeBodyType(double? heightCm, double? weightKg)
        {
            if (!heightCm.HasValue || !weightKg.HasValue || heightCm <= 0)
            {
                return "average";
            }

            var heightMeters = heightCm.Value / 100.0;
            var bmi = weightKg.Value / Math.Pow(heightMeters, 2);
            return bmi switch
            {
                < 18.5 => "slim",
                <= 25 => "average",
                <= 30 => "athletic",
                _ => "broad"
            };
        }

        private static string CleanErrorMessage(string message)
        {
            if (string.IsNullOrWhiteSpace(message))
            {
                return "Please try again.";
            }

            var cleaned = message.Replace("\r", " ").Replace("\n", " ").Trim();
            return cleaned.Length > 360 ? $"{cleaned[..360]}..." : cleaned;
        }

        private async Task<bool> IsAuthenticatedAsync()
        {
            return await GetAuthenticatedUserAsync() != null;
        }

        private async Task<AuthUserDto?> GetAuthenticatedUserAsync()
        {
            var token = Request.Cookies["dt_token"];
            if (string.IsNullOrWhiteSpace(token))
            {
                return null;
            }

            var user = await _auth.GetMeAsync(token);
            if (user != null)
            {
                return user;
            }

            Response.Cookies.Delete("dt_token");
            Response.Cookies.Delete("dt_user_email");
            Response.Cookies.Delete("dt_user_name");
            return null;
        }

        private void ClearAuthCookies()
        {
            Response.Cookies.Delete("dt_token");
            Response.Cookies.Delete("dt_user_email");
            Response.Cookies.Delete("dt_user_name");
        }
    }
}
