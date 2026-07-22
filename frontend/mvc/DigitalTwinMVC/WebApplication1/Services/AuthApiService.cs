using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using DigitalTwinMVC.Models;

namespace DigitalTwinMVC.Services
{
    public class AuthApiService
    {
        private readonly HttpClient _http;
        private readonly JsonSerializerOptions _jsonOptions = new()
        {
            PropertyNameCaseInsensitive = true
        };

        public AuthApiService(HttpClient http)
        {
            _http = http;
        }

        public async Task<RegisterResponse> RegisterAsync(RegisterViewModel model)
        {
            return await PostAsync<RegisterResponse>("/auth/register", new
            {
                full_name = model.FullName,
                email = model.Email,
                password = model.Password,
                confirm_password = model.ConfirmPassword
            });
        }

        public async Task<AuthTokenResponse> VerifyEmailAsync(VerifyEmailViewModel model)
        {
            return await PostAsync<AuthTokenResponse>("/auth/verify-email", new
            {
                email = model.Email,
                code = model.Code
            });
        }

        public async Task ResendVerificationAsync(string email)
        {
            await PostAsync<JsonElement>("/auth/resend-verification", new { email });
        }

        public async Task<AuthTokenResponse> LoginAsync(LoginViewModel model)
        {
            return await PostAsync<AuthTokenResponse>("/auth/login", new
            {
                email = model.Email,
                password = model.Password
            });
        }

        public async Task ForgotPasswordAsync(ForgotPasswordViewModel model)
        {
            await PostAsync<JsonElement>("/auth/forgot-password", new { email = model.Email });
        }

        public async Task ResetPasswordAsync(ResetPasswordViewModel model)
        {
            await PostAsync<JsonElement>("/auth/reset-password", new
            {
                token = model.Token,
                password = model.Password,
                confirm_password = model.ConfirmPassword
            });
        }

        public async Task<AuthUserDto?> GetMeAsync(string token)
        {
            using var request = new HttpRequestMessage(HttpMethod.Get, "/auth/me");
            request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", token);
            var response = await _http.SendAsync(request);
            if (!response.IsSuccessStatusCode)
            {
                return null;
            }
            var json = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<AuthUserDto>(json, _jsonOptions);
        }

        private async Task<T> PostAsync<T>(string path, object payload)
        {
            var json = JsonSerializer.Serialize(payload);
            var response = await _http.PostAsync(path, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await response.Content.ReadAsStringAsync();
            if (!response.IsSuccessStatusCode)
            {
                var message = ExtractError(body);
                throw new InvalidOperationException(message);
            }
            return JsonSerializer.Deserialize<T>(body, _jsonOptions)!;
        }

        private static string ExtractError(string body)
        {
            try
            {
                using var doc = JsonDocument.Parse(body);
                if (doc.RootElement.TryGetProperty("detail", out var detail))
                {
                    return detail.ValueKind == JsonValueKind.String ? detail.GetString() ?? "Request failed" : detail.ToString();
                }
            }
            catch
            {
                // Fall through to raw body.
            }
            return string.IsNullOrWhiteSpace(body) ? "Request failed" : body;
        }
    }
}
