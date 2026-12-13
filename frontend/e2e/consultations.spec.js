import { test, expect } from "@playwright/test";

test.describe("Styling and shade consultations", () => {
  test("loads the consultation page", async ({ page }) => {
    await page.goto("/consultations");

    await expect(page.locator("body")).toBeVisible();
  });

  test("displays a booking form or available appointment information", async ({ page }) => {
    await page.goto("/consultations");

    const mainContent = page.locator("main");

    const bookingForm = mainContent.locator(
      '[data-testid="consultation-form"], form'
    );

    const availability = mainContent.getByText(
      /available appointments|choose a date|book a consultation|consultation/i
    );

    await expect(bookingForm.or(availability).first()).toBeVisible();
  });
});