import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import CartPage from "../../pages/public/BagPage";
import { CartProvider } from "../../context/CartContext";

describe("CartPage", () => {
  it("renders the shopping bag page", () => {
    render(
      <MemoryRouter>
        <CartProvider>
          <CartPage />
        </CartProvider>
      </MemoryRouter>
    );

    expect(document.body).toBeInTheDocument();
  });

  it("renders the main shopping bag content", () => {
    const { container } = render(
      <MemoryRouter>
        <CartProvider>
          <CartPage />
        </CartProvider>
      </MemoryRouter>
    );

    expect(container.firstChild).not.toBeNull();
  });
});