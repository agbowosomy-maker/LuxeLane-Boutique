import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import HomePage from "../../pages/public/HomePage";
import { CartProvider } from "../../context/CartContext";

describe("HomePage", () => {
  it("renders without crashing", () => {
    render(
      <MemoryRouter>
        <CartProvider>
          <HomePage />
        </CartProvider>
      </MemoryRouter>
    );

    expect(document.body).toBeInTheDocument();
  });

  it("displays the homepage content", () => {
    const { container } = render(
      <MemoryRouter>
        <CartProvider>
          <HomePage />
        </CartProvider>
      </MemoryRouter>
    );

    expect(container.firstChild).not.toBeNull();
  });
});