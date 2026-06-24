import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  plugins: [react()],

  test: {
    environment: "jsdom",
    setupFiles: ["./tests/setup.jsx"],
    globals: true,

    include: [
      "tests/unit/**/*.{test,spec}.{js,jsx}",
      "tests/components/**/*.{test,spec}.{js,jsx}",
      "tests/hooks/**/*.{test,spec}.{js,jsx}",
      "tests/pages/**/*.{test,spec}.{js,jsx}",
    ],

    exclude: ["e2e/**", "node_modules/**", ".next/**"],
  },

  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
});