// Vite settings
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // Must match frontend_origin in the backend (CORS)
    port: 5173,
    strictPort: true,
    // Needed so changes are noticed on /mnt/d in WSL
    watch: { usePolling: true },
  },
   // Test settings: fake browser and shared setup
  test: { environment: "jsdom", globals: true, setupFiles: "./src/test/setup.js" },
});

