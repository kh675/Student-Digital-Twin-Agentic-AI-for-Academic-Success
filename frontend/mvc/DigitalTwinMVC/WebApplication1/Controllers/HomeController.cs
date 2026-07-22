using System.Diagnostics;
using DigitalTwinMVC.Models;
using DigitalTwinMVC.Services;
using Microsoft.AspNetCore.Mvc;
using WebApplication1.Models;

namespace WebApplication1.Controllers
{
    public class HomeController : Controller
    {
        private readonly ILogger<HomeController> _logger;
        private readonly DigitalTwinService _digitalTwinService;
        private readonly AuthApiService _auth;

        public HomeController(
            ILogger<HomeController> logger,
            DigitalTwinService digitalTwinService,
            AuthApiService auth)
        {
            _logger = logger;
            _digitalTwinService = digitalTwinService;
            _auth = auth;
        }

        public async Task<IActionResult> Index()
        {
            if (!await IsAuthenticatedAsync())
            {
                return View();
            }

            var currentTwin = await _digitalTwinService.GetCurrentDigitalTwinAsync();
            if (!currentTwin.HasValue)
            {
                return RedirectToAction("Create", "Student");
            }

            return View(currentTwin.Value);
        }

        public IActionResult Privacy()
        {
            return View();
        }

        [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
        public IActionResult Error()
        {
            return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
        }

        private async Task<bool> IsAuthenticatedAsync()
        {
            var token = Request.Cookies["dt_token"];
            if (string.IsNullOrWhiteSpace(token))
            {
                return false;
            }

            var user = await _auth.GetMeAsync(token);
            if (user != null)
            {
                return true;
            }

            Response.Cookies.Delete("dt_token");
            Response.Cookies.Delete("dt_user_email");
            Response.Cookies.Delete("dt_user_name");
            return false;
        }
    }
}
