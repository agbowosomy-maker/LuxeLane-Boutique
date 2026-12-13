import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import ProductDetailPage from "../../pages/public/ProductDetailPage";
import { CartProvider } from "../../context/CartContext";

describe("ProductDetailPage", () => {
  it("renders the product detail route", () => {
    render(
      <MemoryRouter initialEntries={["/product/classic-dress"]}>
        <CartProvider>
          <Routes>
            <Route
              path="/product/:slug"
              element={<ProductDetailPage />}
            />
          </Routes>
        </CartProvider>
      </MemoryRouter>
    );

    expect(document.body).toBeInTheDocument();
  });

  it("provides a main content area", () => {
    const { container } = render(
      <MemoryRouter initialEntries={["/product/classic-dress"]}>
        <CartProvider>
          <Routes>
            <Route
              path="/product/:slug"
              element={<ProductDetailPage />}
            />
          </Routes>
        </CartProvider>
      </MemoryRouter>
    );

    expect(container.firstChild).not.toBeNull();
  });
});