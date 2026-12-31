import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // The built screens are kept in the Python package, so running the app needs only Python.
  build: {
    outDir: "../src/factory/web/static",
    emptyOutDir: true,
    // Fonts must stay files of their own: the page's rules refuse fonts inside the style sheet.
    assetsInlineLimit: 0,
  },
  server: { proxy: { "/api": "http://127.0.0.1:8765", "/preview": "http://127.0.0.1:8765" } },
  test: { environment: "jsdom", globals: true, setupFiles: "src/test/setup.ts", css: false, testTimeout: 30_000 },
});
