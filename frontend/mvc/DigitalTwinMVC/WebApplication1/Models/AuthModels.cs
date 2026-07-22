using System.ComponentModel.DataAnnotations;
using System.Text.Json.Serialization;

namespace DigitalTwinMVC.Models
{
    public static class AuthValidationMessages
    {
        public const string StrongPassword = "Password must be at least 8 characters and include uppercase, lowercase, number, and special character.";
    }

    public class LoginViewModel
    {
        [Required, EmailAddress]
        public string Email { get; set; } = "";

        [Required]
        public string Password { get; set; } = "";
    }

    public class RegisterViewModel
    {
        [Required]
        public string FullName { get; set; } = "";

        [Required, EmailAddress]
        public string Email { get; set; } = "";

        [Required]
        [RegularExpression(@"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$", ErrorMessage = AuthValidationMessages.StrongPassword)]
        public string Password { get; set; } = "";

        [Required, Compare(nameof(Password))]
        public string ConfirmPassword { get; set; } = "";
    }

    public class ForgotPasswordViewModel
    {
        [Required, EmailAddress]
        public string Email { get; set; } = "";
    }

    public class VerifyEmailViewModel
    {
        [Required, EmailAddress]
        public string Email { get; set; } = "";

        [Required]
        [RegularExpression(@"^\d{6}$", ErrorMessage = "Verification code must be 6 digits.")]
        public string Code { get; set; } = "";
    }

    public class ResetPasswordViewModel
    {
        [Required]
        public string Token { get; set; } = "";

        [Required]
        [RegularExpression(@"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$", ErrorMessage = AuthValidationMessages.StrongPassword)]
        public string Password { get; set; } = "";

        [Required, Compare(nameof(Password))]
        public string ConfirmPassword { get; set; } = "";
    }

    public class AuthUserDto
    {
        [JsonPropertyName("id")]
        public int Id { get; set; }

        [JsonPropertyName("email")]
        public string Email { get; set; } = "";

        [JsonPropertyName("full_name")]
        public string? FullName { get; set; }

        [JsonPropertyName("auth_provider")]
        public string AuthProvider { get; set; } = "";

        [JsonPropertyName("profile_picture")]
        public string? ProfilePicture { get; set; }

        [JsonPropertyName("role")]
        public string Role { get; set; } = "student";

        [JsonPropertyName("is_active")]
        public bool IsActive { get; set; }

        [JsonPropertyName("email_verified")]
        public bool EmailVerified { get; set; }
    }

    public class RegisterResponse
    {
        [JsonPropertyName("requires_verification")]
        public bool RequiresVerification { get; set; }

        [JsonPropertyName("email")]
        public string Email { get; set; } = "";

        [JsonPropertyName("message")]
        public string Message { get; set; } = "";
    }

    public class AuthTokenResponse
    {
        [JsonPropertyName("access_token")]
        public string AccessToken { get; set; } = "";

        [JsonPropertyName("token_type")]
        public string TokenType { get; set; } = "bearer";

        [JsonPropertyName("user")]
        public AuthUserDto User { get; set; } = new();
    }
}
