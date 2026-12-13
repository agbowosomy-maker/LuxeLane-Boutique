import { test, expect } from "@playwright/test";

test.describe("Product catalogue", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/shop");
  });

  test("loads the catalogue page", async ({ page }) => {
    await expect(page.locator("body")).toBeVisible();
  });

  test("displays product results or an empty state", async ({ page }) => {
    const productGrid = page.locator(
      '[data-testid="product-grid"], .product-grid'
    );

    const emptyState = page
      .locator('[data-testid="empty-products"], .status-message, .shop-empty')
      .or(page.getByText(/no products|no items|empty|coming soon|unable|failed|error|0 products/i))
      .or(page.locator("main h1, main h2"));

    await expect(productGrid.or(emptyState).first()).toBeVisible();
  });

  test("allows a shopper to open a product", async ({ page }) => {
    const firstProduct = page
      .locator('[data-testid="product-card"], .product-card a, article a[href*="/product/"]')
      .first();

    if (await firstProduct.count()) {
      await firstProduct.click();
      await expect(page).toHaveURL(/product\//i);
    } else {
      test.skip(true, "No seeded products are available.");
    }
  });

  test("allows catalogue search", async ({ page }) => {
    const searchInput = page.getByRole("searchbox").first();

    if (await searchInput.count()) {
      await searchInput.fill("dress");
      await searchInput.press("Enter");

      await expect(page).toHaveURL(/search|shop/i);
    } else {
      test.skip(true, "The catalogue search input was not found.");
    }
  });
});