import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: ".",
  testMatch: "*.spec.ts",
  timeout: 60_000,
  retries: 0,
  reporter: [["list"], ["junit", { outputFile: "../reports/e2e/TEST-journey.xml" }]],
  use: {
    baseURL: process.env.BASE_URL ?? "http://localhost:8080",
    // A browser that is already on the machine, if the one Playwright fetches can't be.
    launchOptions: process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {},
  },
});
