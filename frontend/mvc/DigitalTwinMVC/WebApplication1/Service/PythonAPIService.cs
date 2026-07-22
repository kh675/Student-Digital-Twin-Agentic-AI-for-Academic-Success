using DigitalTwinMVC.Models;
using System.Text.Json;
using System.Text;

namespace DigitalTwinMVC.Services
{
    public class PythonAPIService
    {
        private readonly HttpClient _httpClient;
        private readonly ILogger<PythonAPIService> _logger;
        private readonly string _apiBaseUrl;

        public PythonAPIService(HttpClient httpClient, IConfiguration configuration, ILogger<PythonAPIService> logger)
        {
            _httpClient = httpClient;
            _logger = logger;
            _apiBaseUrl = configuration["PythonAPI:BaseUrl"] ?? "http://localhost:8000";
            _httpClient.BaseAddress = new Uri(_apiBaseUrl);
            _httpClient.Timeout = TimeSpan.FromSeconds(30);
        }

        /// <summary>
        /// إرسال بيانات الطالب للـ Python API والحصول على التوصيات
        /// </summary>
        public async Task<RecommendationResponse?> CreateDigitalTwin(StudentData studentData)
        {
            try
            {
                _logger.LogInformation("Sending request to Python API for student: {StudentId}", studentData.StudentId);

                // تحويل البيانات لـ JSON
                var options = new JsonSerializerOptions
                {
                    PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
                    WriteIndented = true
                };

                var jsonContent = JsonSerializer.Serialize(studentData, options);
                var content = new StringContent(jsonContent, Encoding.UTF8, "application/json");

                // إرسال POST request
                var response = await _httpClient.PostAsync("/create-digital-twin", content);

                if (response.IsSuccessStatusCode)
                {
                    var responseContent = await response.Content.ReadAsStringAsync();
                    _logger.LogInformation("Received successful response from Python API");

                    var result = JsonSerializer.Deserialize<RecommendationResponse>(responseContent, options);
                    return result;
                }
                else
                {
                    var errorContent = await response.Content.ReadAsStringAsync();
                    _logger.LogError("Python API returned error: {StatusCode} - {Error}",
                        response.StatusCode, errorContent);
                    return null;
                }
            }
            catch (HttpRequestException ex)
            {
                _logger.LogError(ex, "HTTP error while calling Python API");
                throw new Exception("Failed to connect to AI service. Please ensure the Python API is running.", ex);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error calling Python API");
                throw;
            }
        }

        /// <summary>
        /// فحص صحة الـ Python API
        /// </summary>
        public async Task<bool> CheckHealthAsync()
        {
            try
            {
                var response = await _httpClient.GetAsync("/health");
                return response.IsSuccessStatusCode;
            }
            catch
            {
                return false;
            }
        }
    }
}
