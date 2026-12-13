import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Header from "../../layout/Header";
import { CartProvider } from "../../context/CartContext";
import { AuthProvider } from "../../context/AuthContext";

describe("Header", () => {
  it("renders the site navigation", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <Header />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(
      screen.getAllByRole("navigation")[0]
    ).toBeInTheDocument();
  });

  it("provides a link to the homepage", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <Header />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(
      screen.getAllByRole("link", { name: /home|luxelane/i })[0]
    ).toBeInTheDocument();
  });
});