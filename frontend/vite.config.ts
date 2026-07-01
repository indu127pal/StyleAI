import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Proxies /api to the FastAPI backend during development.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        // Use 127.0.0.1 (not "localhost") so the proxy stays on IPv4 and
        // matches uvicorn's default bind. On macOS "localhost" often resolves
        // to ::1 (IPv6) first, which uvicorn isn't listening on → ECONNREFUSED.
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
