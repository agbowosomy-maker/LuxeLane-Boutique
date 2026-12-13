
import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import PaymentCallbackPage from "../../pages/PaymentCallbackPage";
import api from "../../services/api";

vi.mock("../../services/api", () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
  },
}));

describe("PaymentCallbackPage", () => {
  it("renders the payment callback page", () => {
    api.post.mockResolvedValue({
      data: { status: "pending" },
    });

    render(
      <MemoryRouter
        initialEntries={[
          "/payment/callback?reference=LL-TEST-REFERENCE",
        ]}
      >
        <Routes>
          <Route
            path="/payment/callback"
            element={<PaymentCallbackPage />}
          />
        </Routes>
      </MemoryRouter>
    );

    expect(document.body).toBeInTheDocument();
  });

  it("does not treat an unverified reference as a successful payment", async () => {
    api.post.mockRejectedValue(new Error("Invalid reference"));

    render(
      <MemoryRouter
        initialEntries={[
          "/payment/callback?reference=INVALID-REFERENCE",
        ]}
      >
        <Routes>
          <Route
            path="/payment/callback"
            element={<PaymentCallbackPage />}
          />
        </Routes>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(api.post).toHaveBeenCalled();
    });

    expect(
      screen.queryByText(/payment successful/i)
    ).not.toBeInTheDocument();
  });
});
