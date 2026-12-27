import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/chat": "http://127.0.0.1:8000",
      "/goals": "http://127.0.0.1:8000",
      "/approvals": "http://127.0.0.1:8000",
      "/connectors": "http://127.0.0.1:8000",
      "/tasks": "http://127.0.0.1:8000",
      "/health": "http://127.0.0.1:8000"
    }
  },
  build: {
    outDir: "dist",
    emptyOutDir: true
  }
});
