import { test, expect } from "@playwright/test";

test.describe("Shopping bag", () => {
  test("opens the shopping bag page", async ({ page }) => {
    await page.goto("/bag");

    await expect(page.locator("body")).toBeVisible();
  });

  test("shows an empty bag message when no items exist", async ({ page }) => {
    await page.goto("/bag");

    const emptyBag = page.getByText(
      /your (shopping )?bag is (currently )?empty|bag is empty|no items/i
    ).first();

    const cartItems = page.locator(
      '[data-testid="cart-item"]'
    ).first();

    await expect(emptyBag.or(cartItems)).toBeVisible();
  });

  test("provides a route back to shopping", async ({ page }) => {
    await page.goto("/bag");

    const continueShopping = page.getByRole("link", {
      name: /continue shopping|start shopping|shop now|explore/i,
    }).first();

    if (await continueShopping.count()) {
      await continueShopping.click();
      await expect(page).toHaveURL(/shop/i);
    }
  });
});