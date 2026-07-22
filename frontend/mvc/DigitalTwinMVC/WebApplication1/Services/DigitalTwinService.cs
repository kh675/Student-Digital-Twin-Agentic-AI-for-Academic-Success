using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;

namespace DigitalTwinMVC.Services
{
    public class DigitalTwinService
    {
        private readonly HttpClient _http;
        private readonly IHttpContextAccessor _httpContextAccessor;

        public DigitalTwinService(HttpClient http, IHttpContextAccessor httpContextAccessor)
        {
            _http = http;
            _httpContextAccessor = httpContextAccessor;
        }

        public async Task<JsonElement> CreateDigitalTwinAsync(object payload)
        {
            ApplyAuthHeader();
            var json = JsonSerializer.Serialize(payload);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _http.PostAsync("/create_digital_twin", content);
            if (!response.IsSuccessStatusCode)
            {
                var errorContent = await response.Content.ReadAsStringAsync();
                throw new HttpRequestException($"API Error ({response.StatusCode}): {errorContent}");
            }

            var result = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<JsonElement>(result);
        }

        public async Task<JsonElement> GetProfileAsync(string studentId)
        {
            ApplyAuthHeader();
            var response = await _http.GetAsync($"/get_digital_twin/{studentId}");
            response.EnsureSuccessStatusCode();

            var result = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<JsonElement>(result);
        }

        public async Task<JsonElement?> GetCurrentDigitalTwinAsync()
        {
            ApplyAuthHeader();
            var response = await _http.GetAsync("/digital_twin/current");
            if (response.StatusCode == System.Net.HttpStatusCode.NotFound)
            {
                return null;
            }
            response.EnsureSuccessStatusCode();

            var result = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<JsonElement>(result);
        }

        public async Task<JsonElement> UpdateProgressAsync(object payload)
        {
            ApplyAuthHeader();
            var json = JsonSerializer.Serialize(payload);
            var request = new HttpRequestMessage(HttpMethod.Patch, "/digital_twin/progress")
            {
                Content = new StringContent(json, Encoding.UTF8, "application/json")
            };
            var response = await _http.SendAsync(request);
            if (!response.IsSuccessStatusCode)
            {
                var errorContent = await response.Content.ReadAsStringAsync();
                throw new HttpRequestException($"API Error ({response.StatusCode}): {errorContent}");
            }

            var result = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<JsonElement>(result);
        }

        public async Task<JsonElement> UpdatePersonalAsync(object payload)
        {
            ApplyAuthHeader();
            var json = JsonSerializer.Serialize(payload);
            var request = new HttpRequestMessage(HttpMethod.Patch, "/digital_twin/personal")
            {
                Content = new StringContent(json, Encoding.UTF8, "application/json")
            };
            var response = await _http.SendAsync(request);
            response.EnsureSuccessStatusCode();

            var result = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<JsonElement>(result);
        }

        public async Task DeleteAccountAsync()
        {
            ApplyAuthHeader();
            var response = await _http.DeleteAsync("/digital_twin/account");
            response.EnsureSuccessStatusCode();
        }

        public async Task<JsonElement> GetInputOptionsAsync()
        {
            var response = await _http.GetAsync("/input_options");
            response.EnsureSuccessStatusCode();

            var result = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<JsonElement>(result);
        }

        public async Task<byte[]> GetPdfAsync(string pdfUrl)
        {
            ApplyAuthHeader();
            var response = await _http.GetAsync(pdfUrl);
            return await ReadPdfBytesAsync(response);
        }

        public async Task<byte[]> GetCurrentPdfAsync()
        {
            ApplyAuthHeader();
            var response = await _http.GetAsync("/digital_twin/pdf");
            return await ReadPdfBytesAsync(response);
        }

        private static async Task<byte[]> ReadPdfBytesAsync(HttpResponseMessage response)
        {
            var bytes = await response.Content.ReadAsByteArrayAsync();
            if (!response.IsSuccessStatusCode)
            {
                var error = Encoding.UTF8.GetString(bytes);
                throw new HttpRequestException($"PDF export failed ({response.StatusCode}): {error}");
            }

            var contentType = response.Content.Headers.ContentType?.MediaType ?? "";
            var hasPdfSignature = bytes.Length >= 4
                && bytes[0] == (byte)'%'
                && bytes[1] == (byte)'P'
                && bytes[2] == (byte)'D'
                && bytes[3] == (byte)'F';
            if (!contentType.Contains("pdf", StringComparison.OrdinalIgnoreCase) || !hasPdfSignature)
            {
                throw new InvalidDataException("PDF export returned a non-PDF response.");
            }

            return bytes;
        }

        private void ApplyAuthHeader()
        {
            var token = _httpContextAccessor.HttpContext?.Request.Cookies["dt_token"];
            _http.DefaultRequestHeaders.Authorization = string.IsNullOrWhiteSpace(token)
                ? null
                : new AuthenticationHeaderValue("Bearer", token);
        }
    }
}
