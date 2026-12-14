import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import RecoverCartPage from "../../pages/public/RecoverCartPage";
import { useAuth } from "../../hooks/useAuth";
import {
  getRecoveryDetails,
  restoreRecoveredCart,
} from "../../services/cartRecoveryService";

vi.mock("../../hooks/useAuth", () => ({
  useAuth: vi.fn(),
}));

vi.mock("../../services/cartRecoveryService", () => ({
  getRecoveryDetails: vi.fn(),
  restoreRecoveredCart: vi.fn(),
}));

describe("RecoverCartPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    useAuth.mockReturnValue({
      isAuthenticated: false,
      loading: false,
    });
  });

  it("displays recovered cart details", async () => {
    getRecoveryDetails.mockResolvedValue({
      reference: "test-reference",
      items: [
        {
          id: 1,
          product_name: "Test handbag",
          quantity: 1,
          price: "25000",
        },
      ],
      subtotal: "25000",
    });

    render(
      <MemoryRouter initialEntries={["/recover-cart/test-token"]}>
        <Routes>
          <Route
            path="/recover-cart/:token"
            element={<RecoverCartPage />}
          />
        </Routes>
      </MemoryRouter>
    );

    expect(
      await screen.findByText(/test handbag/i)
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: /restore my bag/i })
    ).toBeInTheDocument();
  });

  it("restores the bag successfully", async () => {
    const user = userEvent.setup();

    getRecoveryDetails.mockResolvedValue({
      items: [],
      subtotal: "0.00",
    });

    restoreRecoveredCart.mockResolvedValue({
      message: "Your saved bag has been restored.",
      redirect: "/bag",
    });

    render(
      <MemoryRouter initialEntries={["/recover-cart/test-token"]}>
        <Routes>
          <Route
            path="/recover-cart/:token"
            element={<RecoverCartPage />}
          />
          <Route path="/bag" element={<h1>Shopping bag</h1>} />
        </Routes>
      </MemoryRouter>
    );

    await user.click(
      await screen.findByRole("button", { name: /restore my bag/i })
    );

    await waitFor(() => {
      expect(restoreRecoveredCart).toHaveBeenCalledWith("test-token");
    });

    expect(
      await screen.findByRole("heading", { name: /shopping bag/i })
    ).toBeInTheDocument();
  });

  it("shows an expired-link message", async () => {
    getRecoveryDetails.mockRejectedValue({
      response: { status: 410 },
    });

    render(
      <MemoryRouter initialEntries={["/recover-cart/expired-token"]}>
        <Routes>
          <Route
            path="/recover-cart/:token"
            element={<RecoverCartPage />}
          />
        </Routes>
      </MemoryRouter>
    );

    expect(
      await screen.findByText(/saved-bag link has expired/i)
    ).toBeInTheDocument();
  });
});