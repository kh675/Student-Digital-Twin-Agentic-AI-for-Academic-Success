using DigitalTwinMVC.Services;
using Microsoft.AspNetCore.StaticFiles;

namespace WebApplication1
{
    public class Program
    {
        public static void Main(string[] args)
        {
            var builder = WebApplication.CreateBuilder(args);
            var apiBaseUrl = builder.Configuration["PythonAPI:BaseUrl"] ?? "http://localhost:8000";

            builder.Services.AddControllersWithViews();
            builder.Services.AddHttpContextAccessor();

            builder.Services.AddHttpClient<DigitalTwinService>(client =>
            {
                client.BaseAddress = new Uri(apiBaseUrl);
                client.Timeout = TimeSpan.FromMinutes(20);
            });

            builder.Services.AddHttpClient<AuthApiService>(client =>
            {
                client.BaseAddress = new Uri(apiBaseUrl);
            });

            var app = builder.Build();

            if (!app.Environment.IsDevelopment())
            {
                app.UseExceptionHandler("/Home/Error");
                app.UseHsts();
            }

            app.UseHttpsRedirection();

            var staticFileContentTypes = new FileExtensionContentTypeProvider();
            staticFileContentTypes.Mappings[".glb"] = "model/gltf-binary";
            staticFileContentTypes.Mappings[".gltf"] = "model/gltf+json";
            staticFileContentTypes.Mappings[".bin"] = "application/octet-stream";
            app.UseStaticFiles(new StaticFileOptions
            {
                ContentTypeProvider = staticFileContentTypes
            });
            app.UseRouting();
            app.UseAuthorization();

            app.MapControllerRoute(
                name: "default",
                pattern: "{controller=Home}/{action=Index}/{id?}");

            app.Run();
        }
    }
}
