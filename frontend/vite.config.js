import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { fileURLToPath } from "node:url";

const projectRoot = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, projectRoot, "VITE_");

  console.log("LuxeLane Vite root:", projectRoot);
  console.log("LuxeLane loaded API URL:", env.VITE_API_BASE_URL);

  return {
    root: projectRoot,
    envDir: projectRoot,
    envPrefix: "VITE_",
    plugins: [react()],
    devtools: {
      apply: "serve",
    },
    
    // --- TEST CONFIGURATION ---
    test: {
      globals: true,
      environment: "jsdom",
      setupFiles: "./src/tests/setup.js",
      css: true,
      restoreMocks: true,
      clearMocks: true,
      exclude: ["**/node_modules/**", "**/dist/**", "**/e2e/**"],
      
      // Coverage configuration
      coverage: {
        provider: "v8",
        reporter: ["text", "html"],
        include: ["src/**/*.{js,jsx}"],
        exclude: [
          "src/tests/**",
          "src/main.jsx",
        ],
      },
    },
  };
});
