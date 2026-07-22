using DigitalTwinMVC.Models;
using DigitalTwinMVC.Services;
using Microsoft.AspNetCore.Mvc;

namespace DigitalTwinMVC.Controllers
{
    public class AuthController : Controller
    {
        private readonly AuthApiService _auth;
        private readonly IConfiguration _configuration;

        public AuthController(AuthApiService auth, IConfiguration configuration)
        {
            _auth = auth;
            _configuration = configuration;
        }

        [HttpGet]
        public IActionResult Login(string? returnUrl = null)
        {
            ViewData["ReturnUrl"] = returnUrl;
            return View(new LoginViewModel());
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Login(LoginViewModel model, string? returnUrl = null)
        {
            ViewData["ReturnUrl"] = returnUrl;
            if (!ModelState.IsValid)
            {
                return View(model);
            }

            try
            {
                var response = await _auth.LoginAsync(model);
                SetAuthCookies(response);
                return RedirectToLocal(returnUrl);
            }
            catch (Exception ex)
            {
                if (ex.Message.Contains("not verified", StringComparison.OrdinalIgnoreCase))
                {
                    TempData["SuccessMessage"] = ex.Message;
                    return RedirectToAction(nameof(VerifyEmail), new { email = model.Email });
                }
                ModelState.AddModelError("", ex.Message);
                return View(model);
            }
        }

        [HttpGet]
        public IActionResult Register(string? returnUrl = null)
        {
            ViewData["ReturnUrl"] = returnUrl;
            return View(new RegisterViewModel());
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Register(RegisterViewModel model, string? returnUrl = null)
        {
            ViewData["ReturnUrl"] = returnUrl;
            if (!ModelState.IsValid)
            {
                return View(model);
            }

            try
            {
                var response = await _auth.RegisterAsync(model);
                TempData["SuccessMessage"] = response.Message;
                return RedirectToAction(nameof(VerifyEmail), new { email = response.Email, returnUrl });
            }
            catch (Exception ex)
            {
                ModelState.AddModelError("", ex.Message);
                return View(model);
            }
        }

        [HttpGet]
        public IActionResult VerifyEmail(string? email = null, string? returnUrl = null)
        {
            ViewData["ReturnUrl"] = returnUrl;
            return View(new VerifyEmailViewModel { Email = email ?? "" });
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> VerifyEmail(VerifyEmailViewModel model, string? returnUrl = null)
        {
            ViewData["ReturnUrl"] = returnUrl;
            if (!ModelState.IsValid)
            {
                return View(model);
            }

            try
            {
                var response = await _auth.VerifyEmailAsync(model);
                SetAuthCookies(response);
                return RedirectToLocal(returnUrl);
            }
            catch (Exception ex)
            {
                ModelState.AddModelError("", ex.Message);
                return View(model);
            }
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> ResendVerification(string email, string? returnUrl = null)
        {
            if (!string.IsNullOrWhiteSpace(email))
            {
                await _auth.ResendVerificationAsync(email);
            }
            TempData["SuccessMessage"] = "If this account needs verification, a new code has been sent.";
            return RedirectToAction(nameof(VerifyEmail), new { email, returnUrl });
        }

        [HttpGet]
        public IActionResult ForgotPassword()
        {
            return View(new ForgotPasswordViewModel());
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> ForgotPassword(ForgotPasswordViewModel model)
        {
            if (!ModelState.IsValid)
            {
                return View(model);
            }

            await _auth.ForgotPasswordAsync(model);
            TempData["SuccessMessage"] = "If that email exists, a reset link has been sent.";
            return RedirectToAction(nameof(Login));
        }

        [HttpGet]
        public IActionResult ResetPassword(string? token = null)
        {
            return View(new ResetPasswordViewModel { Token = token ?? "" });
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> ResetPassword(ResetPasswordViewModel model)
        {
            if (!ModelState.IsValid)
            {
                return View(model);
            }

            try
            {
                await _auth.ResetPasswordAsync(model);
                TempData["SuccessMessage"] = "Password reset successfully. You can login now.";
                return RedirectToAction(nameof(Login));
            }
            catch (Exception ex)
            {
                ModelState.AddModelError("", ex.Message);
                return View(model);
            }
        }

        [HttpGet]
        public IActionResult GoogleLogin()
        {
            var apiBaseUrl = _configuration["PythonAPI:BaseUrl"] ?? "http://127.0.0.1:8000";
            var callback = Url.Action(nameof(GoogleCallback), "Auth", null, Request.Scheme) ?? "http://localhost:5000/Auth/GoogleCallback";
            return Redirect($"{apiBaseUrl}/auth/google/login?frontend_callback={Uri.EscapeDataString(callback)}");
        }

        [HttpGet]
        public async Task<IActionResult> GoogleCallback(string? token = null, string? error = null)
        {
            if (!string.IsNullOrWhiteSpace(error))
            {
                TempData["ErrorMessage"] = error;
                return RedirectToAction(nameof(Login));
            }

            if (string.IsNullOrWhiteSpace(token))
            {
                TempData["ErrorMessage"] = "Google login did not return a valid token.";
                return RedirectToAction(nameof(Login));
            }

            var user = await _auth.GetMeAsync(token);
            if (user == null)
            {
                TempData["ErrorMessage"] = "Google login token is invalid or expired.";
                return RedirectToAction(nameof(Login));
            }

            SetAuthCookies(new AuthTokenResponse { AccessToken = token, User = user });
            return RedirectToAction("Index", "Student");
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public IActionResult Logout()
        {
            ClearAuthCookies();
            return RedirectToAction("Index", "Student");
        }

        private IActionResult RedirectToLocal(string? returnUrl)
        {
            if (!string.IsNullOrWhiteSpace(returnUrl) && Url.IsLocalUrl(returnUrl))
            {
                return Redirect(returnUrl);
            }
            return RedirectToAction("Index", "Student");
        }

        private void SetAuthCookies(AuthTokenResponse response)
        {
            var secureSetting = _configuration["CookieSettings:Secure"];
            var secure = secureSetting != null
                ? string.Equals(secureSetting, "true", StringComparison.OrdinalIgnoreCase)
                : Request.IsHttps;
            var options = new CookieOptions
            {
                HttpOnly = true,
                Secure = secure,
                SameSite = SameSiteMode.Lax,
                Expires = DateTimeOffset.UtcNow.AddDays(7)
            };
            Response.Cookies.Append("dt_token", response.AccessToken, options);
            Response.Cookies.Append("dt_user_email", response.User.Email ?? "", options);
            Response.Cookies.Append("dt_user_name", response.User.FullName ?? response.User.Email ?? "", options);
        }

        private void ClearAuthCookies()
        {
            Response.Cookies.Delete("dt_token");
            Response.Cookies.Delete("dt_user_email");
            Response.Cookies.Delete("dt_user_name");
        }
    }
}
