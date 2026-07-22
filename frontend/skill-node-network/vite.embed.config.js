import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
var __dirname = dirname(fileURLToPath(import.meta.url));
export default defineConfig({
    plugins: [react()],
    build: {
        outDir: "dist-embed",
        sourcemap: true,
        lib: {
            entry: resolve(__dirname, "src/embed.tsx"),
            name: "SkillNodeNetwork",
            formats: ["es", "iife"],
            fileName: function (format) { return "skill-node-network.".concat(format, ".js"); }
        }
    }
});
