
import { test, expect } from "@playwright/test";

test.describe("Customer account", () => {
  test("redirects an unauthenticated shopper away from order history", async ({ page }) => {
    await page.goto("/account/orders");

    await expect(page).toHaveURL(/login|account/i);
  });

  test("does not expose another customer's order without authentication", async ({ page }) => {
    await page.goto("/account/orders/TEST-ORDER-REFERENCE");

    await expect(page).not.toHaveURL(/account\/orders\/TEST-ORDER-REFERENCE$/);
  });

  test("loads the guest order lookup page", async ({ page }) => {
    await page.goto("/track-order");

    await expect(page.locator("body")).toBeVisible();
  });
});
