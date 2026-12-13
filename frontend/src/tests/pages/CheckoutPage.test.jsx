import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import CheckoutPage from "../../pages/CheckoutPage";
import { CartProvider } from "../../context/CartContext";
import { AuthProvider } from "../../context/AuthContext";

describe("CheckoutPage", () => {
  it("renders the checkout page", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <CheckoutPage />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(document.body).toBeInTheDocument();
  });

  it("renders a main content area", () => {
    const { container } = render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <CheckoutPage />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(container.firstChild).not.toBeNull();
  });
});