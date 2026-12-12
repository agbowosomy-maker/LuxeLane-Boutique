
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
  };
});
