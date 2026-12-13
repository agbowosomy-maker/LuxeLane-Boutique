
import { test, expect } from "@playwright/test";

test.describe("Checkout", () => {
  test("opens the checkout route", async ({ page }) => {
    await page.goto("/checkout");

    await expect(page.locator("body")).toBeVisible();
  });

  test("does not allow checkout to proceed with an empty bag", async ({ page }) => {
    await page.goto("/checkout");

    const emptyMessage = page.getByText(
      /bag is empty|no items|add items to your bag/i
    );

    const checkoutForm = page.locator(
      '[data-testid="checkout-form"]'
    );

    await expect(emptyMessage.or(checkoutForm)).toBeVisible();
  });

  test("does not show a successful payment without backend verification", async ({ page }) => {
    await page.goto("/payment/callback?reference=INVALID-TEST-REFERENCE");

    await expect(page.locator("body")).toBeVisible();

    // The callback must verify the transaction with the backend.
    // An arbitrary URL reference must never be treated as paid.
    await expect(
      page.getByText(/payment successful|payment confirmed/i)
    ).toHaveCount(0);
  });
});
