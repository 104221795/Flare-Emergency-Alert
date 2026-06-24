import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 60000,
  expect: { timeout: 5000 },
  use: {
    baseURL: "http://localhost:3001",
    trace: "on-first-retry"
  },
  webServer: {
    command: "npm run dev -- -p 3001",
    url: "http://localhost:3001",
    reuseExistingServer: !process.env.CI,
    timeout: 120000,
    env: {
      NEXT_PUBLIC_API_URL: "http://backend.test",
      NEXT_PUBLIC_DISPATCH_COUNTDOWN_SECONDS: "1",
      NEXT_PUBLIC_EMAIL_COST_PER_MESSAGE: "0.02",
      NEXT_PUBLIC_TELEGRAM_COST_PER_BROADCAST: "0.10"
    }
  },
  projects: [
    { name: "chrome-desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox-desktop", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit-desktop", use: { ...devices["Desktop Safari"] } },
    { name: "edge-desktop", use: { ...devices["Desktop Edge"], channel: "msedge" } },
    { name: "mobile-chrome", use: { ...devices["Pixel 5"] } },
    { name: "mobile-safari", use: { ...devices["iPhone 13"] } },
    { name: "tablet-safari", use: { ...devices["iPad Pro 11"] } }
  ]
});
