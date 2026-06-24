import { test, expect } from "@playwright/test";

const adminUser = {
  id: 1,
  username: "admin",
  email: "admin@example.com",
  role: "super_admin",
  access_token: "test-token",
  refresh_token: "test-refresh-token",
  token_type: "bearer"
};

async function expectNoHorizontalOverflow(page) {
  const hasHorizontalOverflow = await page.evaluate(() => {
    return document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
  });

  expect(hasHorizontalOverflow).toBe(false);
}

async function signInAsAdmin(page) {
  await page.goto("/");
  await page.evaluate((user) => {
    localStorage.setItem("currentUser", JSON.stringify(user));
  }, adminUser);
}

test.beforeEach(async ({ page }) => {
  await page.route("**/api/conversations", async (route) => route.fulfill({ json: [] }));
  await page.route("**/api/history/resumable", async (route) => route.fulfill({ json: [] }));
  await page.route("**/api/recipients", async (route) => route.fulfill({ json: [
    { id: 1, name: "Alice Parent", department: "Grade 1", email: "alice@example.com", is_active: true },
    { id: 2, name: "Bob Parent", department: "Grade 2", email: "bob@example.com", is_active: true }
  ] }));
  await page.route("**/api/audit/logs", async (route) => route.fulfill({ json: [] }));
  await page.route("**/api/orchestrate/draft", async (route) => route.fulfill({ json: {
    conversation_id: "conv-1",
    correlation_id: "corr-1",
    severity: "Medium",
    draft_status: "success",
    drafter_attempts: 1,
    subject: "Emergency Notice",
    body: "Please remain calm and follow staff instructions.",
    planned_platforms: ["email"],
    fallback_platforms: ["telegram"],
    translation_status: "skipped",
    dispatch_estimate: { total_recipients: 2 },
    template_review: { risk: "low", template_name: "General" }
  } }));
  await page.route("**/api/orchestrate/translate", async (route) => route.fulfill({ json: {
    translations: { vi: { subject: "VI Emergency Notice", body: "VI body" } },
    translation_status: "success",
    needs_translation_review: false
  } }));
  await page.route("**/api/test/email", async (route) => route.fulfill({ json: { ok: true } }));
  await page.route("**/api/test/telegram", async (route) => route.fulfill({ json: { ok: true } }));
  await page.route("**/api/orchestrate/send", async (route) => route.fulfill({ json: {
    ok: true,
    planned_platforms: ["email", "telegram"],
    last_delivery: { ok: true, results: { email: { ok: true, results: [{ recipient: "alice@example.com", status: "sent" }] } } },
    delivery_attempts: [{ results: { email: { ok: true, results: [{ recipient: "alice@example.com", status: "sent" }] } } }],
    monitor: { status: "healthy" }
  } }));
});

test("admin can draft, translate, test-send, approve-send, and see delivery result", async ({ page }) => {
  await signInAsAdmin(page);
  await page.goto("/dashboard");

  await expect(page.getByText("Create Emergency Alert")).toBeVisible();
  await expect(page.getByPlaceholder(/Describe what happened/i)).toBeVisible();
  await expect(page.getByRole("button", { name: /Draft Message/i })).toBeVisible();

  const viewport = page.viewportSize();
  if (viewport?.width && viewport.width < 1103) {
    await expect(page.getByRole("button", { name: /Open navigation menu/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /Open workflow sidebar/i })).toBeVisible();
  } else {
    await expect(page.getByRole("link", { name: /Send Alert/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /User Guide/i })).toBeVisible();
  }

  await expectNoHorizontalOverflow(page);

  await page.getByPlaceholder(/Describe what happened/i).fill("Smoke reported near gym.");
  await page.getByRole("button", { name: /Draft Message/i }).click();
  await expect(page.getByText("Draft Review")).toBeVisible();
  await expectNoHorizontalOverflow(page);

  await page.getByRole("button", { name: /Translate Message/i }).click();
  await expect(page.getByText("Edit Translations")).toBeVisible();
  await expect(page.getByText("Final Dispatch Review")).toBeVisible();
  await expect(page.getByRole("button", { name: /Send Test/i })).toBeVisible();
  await expect(page.getByRole("button", { name: /Approve & Send/i })).toBeVisible();
  await expectNoHorizontalOverflow(page);

  await page.getByRole("button", { name: /Send Test/i }).click();
  await expect(page.getByText(/Dry-run test sent successfully/i)).toBeVisible();
  await page.getByRole("button", { name: /Approve & Send/i }).click();
  await page.getByRole("button", { name: /Confirm & Send/i }).click();
  await expect(page.getByText("Delivery Results")).toBeVisible();
  await expect(page.getByText(/Delivered/i)).toBeVisible();
  await expectNoHorizontalOverflow(page);
});
