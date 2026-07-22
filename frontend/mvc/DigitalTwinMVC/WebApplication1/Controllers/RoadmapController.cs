using Microsoft.AspNetCore.Mvc;

namespace DigitalTwinMVC.Controllers
{
    public class RoadmapController : Controller
    {
        public IActionResult Dashboard()
        {
            return RedirectToAction("Roadmap", "Student");
        }
    }
}
