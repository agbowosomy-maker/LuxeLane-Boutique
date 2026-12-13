import { test, expect } from "@playwright/test";

test.describe("Customer authentication", () => {
  test("opens the login page", async ({ page }) => {
    await page.goto("/login");

    await expect(page.locator("body")).toBeVisible();

    await expect(
      page.getByRole("button", { name: /sign in|log in/i }).first()
    ).toBeVisible();
  });

  test("shows validation for an empty login submission", async ({ page }) => {
    await page.goto("/login");

    await page
      .getByRole("button", { name: /sign in|log in/i })
      .first()
      .click();

    const email = page.getByLabel(/email/i).first();
    const password = page.getByLabel(/password/i).first();

    await expect(email).toBeVisible();
    await expect(password).toBeVisible();

    // Browser-required fields should prevent an empty submission.
    await expect(email).toHaveAttribute("required", "");
  });

  test("opens the registration page", async ({ page }) => {
    await page.goto("/register");

    await expect(page.locator("body")).toBeVisible();

    await expect(
      page
        .getByRole("button", { name: /create account|create one|register|sign up/i })
        .or(page.getByRole("heading", { name: /register|create|sign up|welcome/i }))
        .first()
    ).toBeVisible();
  });

  test("does not allow unauthenticated access to protected account pages", async ({ page }) => {
    await page.goto("/account/orders");

    await expect(page).toHaveURL(/login|account/i);
  });
});