import { test, expect } from "@playwright/test";

const policyRoutes = [
  "/policies/shipping",
  "/policies/returns",
  "/policies/authenticity",
  "/policies/privacy",
  "/policies/terms",
];

test.describe("Store policies", () => {
  for (const route of policyRoutes) {
    test(`loads ${route}`, async ({ page }) => {
      await page.goto(route);

      await expect(page.locator("body")).toBeVisible();
      await expect(page.locator("main").first()).toBeVisible();
    });
  }
});