import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import ProductCard from "../../components/catalog/ProductCard";
import { CartProvider } from "../../context/CartContext";
import { AuthProvider } from "../../context/AuthContext";

const productFixture = {
  id: 1,
  name: "Classic Everyday Dress",
  slug: "classic-everyday-dress",
  price: "45000.00",
  compare_at_price: "55000.00",
  brand: {
    name: "LuxeLane Studio",
  },
  primary_image: {
    image: "/test-images/dress.jpg",
    alt_text: "Classic everyday dress",
  },
  images: [],
  variants: [],
};

describe("ProductCard", () => {
  it("renders the product name", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <ProductCard product={productFixture} />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(
      screen.getByText("Classic Everyday Dress")
    ).toBeInTheDocument();
  });

  it("displays the product price", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <ProductCard product={productFixture} />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(screen.getByText(/45,?000/)).toBeInTheDocument();
  });

  it("links to the product detail page", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CartProvider>
            <ProductCard product={productFixture} />
          </CartProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(
      screen.getAllByRole("link", { name: /classic everyday dress/i })[0]
    ).toHaveAttribute("href", "/product/classic-everyday-dress");
  });
});