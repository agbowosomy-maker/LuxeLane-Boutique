import { test, expect } from "@playwright/test";

test.describe("LuxeLane homepage", () => {
  test("loads the homepage successfully", async ({ page }) => {
    await page.goto("/");

    await expect(page).toHaveTitle(/LuxeLane/i);
    await expect(page.locator("body")).toBeVisible();
  });

  test("displays the main navigation", async ({ page }) => {
    await page.goto("/");

    await expect(
      page.getByRole("navigation").first()
    ).toBeVisible();
  });

  test("allows shoppers to navigate to the catalogue", async ({ page }) => {
    await page.goto("/");

    const shopLink = page.getByRole("link", {
      name: /shop|shop now|discover/i,
    }).first();

    await expect(shopLink).toBeVisible();
    await shopLink.click();

    await expect(page).toHaveURL(/shop|catalogue/i);
  });

  test("displays the footer", async ({ page }) => {
    await page.goto("/");

    await expect(page.locator("footer")).toBeVisible();
  });
});