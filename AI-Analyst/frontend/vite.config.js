import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Proxy /api calls to the Express backend so the frontend can call them
// without CORS or hardcoded URLs.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:5000",
    },
  },
});
