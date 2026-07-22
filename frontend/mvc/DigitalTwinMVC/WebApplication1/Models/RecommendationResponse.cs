namespace DigitalTwinMVC.Models
{
    public class RecommendationResponse
    {
        public string StudentId { get; set; } = string.Empty;
        public string FullName { get; set; } = string.Empty;
        public string PredictedCareer { get; set; } = string.Empty;
        public double Confidence { get; set; }

        public List<CourseRecommendation> RecommendedCourses { get; set; } = new();
        public List<JobRecommendation> RecommendedJobs { get; set; } = new();
        public SkillGaps SkillGaps { get; set; } = new();
        public List<string> CareerPath { get; set; } = new();
        public Recommendations Recommendations { get; set; } = new();
    }

    public class CourseRecommendation
    {
        public string CourseName { get; set; } = string.Empty;
        public string Provider { get; set; } = string.Empty;
        public string Duration { get; set; } = string.Empty;
        public double RelevanceScore { get; set; }
        public string? Url { get; set; }
    }

    public class JobRecommendation
    {
        public string JobTitle { get; set; } = string.Empty;
        public string Company { get; set; } = string.Empty;
        public double MatchScore { get; set; }
        public string JobLevel { get; set; } = string.Empty;
        public string? Description { get; set; }
    }

    public class SkillGaps
    {
        public List<string> MissingSkills { get; set; } = new();
        public List<string> MatchingSkills { get; set; } = new();
        public List<PrioritySkill> PrioritySkills { get; set; } = new();
    }

    public class PrioritySkill
    {
        public string Skill { get; set; } = string.Empty;
        public int PriorityScore { get; set; }
        public int AppearsInJobs { get; set; }
    }

    public class Recommendations
    {
        public List<string> ImmediateFocus { get; set; } = new();
        public List<string> CareerPaths { get; set; } = new();
    }
}

