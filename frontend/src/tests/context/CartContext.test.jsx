import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { CartProvider } from "../../context/CartContext";

describe("CartContext", () => {
  it("renders children inside CartProvider", () => {
    render(
      <CartProvider>
        <div>Cart Ready</div>
      </CartProvider>
    );

    expect(screen.getByText("Cart Ready")).toBeInTheDocument();
  });
});
