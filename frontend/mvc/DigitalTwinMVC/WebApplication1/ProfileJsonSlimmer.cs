using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace DigitalTwinMVC
{
    public static class ProfileJsonSlimmer
    {
        public static string ToBase64(JsonElement profile)
        {
            return Convert.ToBase64String(Encoding.UTF8.GetBytes(ToJson(profile)));
        }

        public static string ToJson(JsonElement profile)
        {
            JsonNode? node;
            try
            {
                node = JsonNode.Parse(profile.GetRawText());
            }
            catch
            {
                return profile.GetRawText();
            }

            if (node is not JsonObject root)
            {
                return profile.GetRawText();
            }

            root.Remove("result_sections");
            RemoveHeavyFields(root);

            if (root["digital_twin"] is JsonObject twin)
            {
                twin.Remove("input_summary");
                twin.Remove("result_sections");
                twin.Remove("avatar_dashboard_data");
                RemoveHeavyFields(twin);
            }

            return root.ToJsonString(new JsonSerializerOptions
            {
                Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping
            });
        }

        private static void RemoveHeavyFields(JsonNode? node)
        {
            if (node is JsonObject obj)
            {
                var keys = obj.Select(pair => pair.Key).ToList();
                foreach (var key in keys)
                {
                    if (IsHeavyField(key))
                    {
                        obj.Remove(key);
                        continue;
                    }

                    RemoveHeavyFields(obj[key]);
                }
                return;
            }

            if (node is JsonArray array)
            {
                foreach (var item in array)
                {
                    RemoveHeavyFields(item);
                }
            }
        }

        private static bool IsHeavyField(string key)
        {
            return key.Equals("data_url", StringComparison.OrdinalIgnoreCase)
                || key.Equals("image_base64", StringComparison.OrdinalIgnoreCase)
                || key.Equals("base64", StringComparison.OrdinalIgnoreCase)
                || key.Equals("raw_bytes", StringComparison.OrdinalIgnoreCase)
                || key.Equals("raw_photo_bytes", StringComparison.OrdinalIgnoreCase);
        }
    }
}
