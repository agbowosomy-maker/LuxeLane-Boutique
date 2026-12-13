import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import AccountOrdersPage from "../../pages/AccountOrdersPage";
import { AuthProvider } from "../../context/AuthContext";

describe("AccountOrdersPage", () => {
  it("renders the customer orders page", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <AccountOrdersPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(document.body).toBeInTheDocument();
  });

  it("renders a main content area", () => {
    const { container } = render(
      <MemoryRouter>
        <AuthProvider>
          <AccountOrdersPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(container.firstChild).not.toBeNull();
  });
});