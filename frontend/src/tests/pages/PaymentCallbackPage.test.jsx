import {
  describe,
  it,
  expect,
  vi,
} from "vitest";

import {
  render,
  screen,
  waitFor,
} from "@testing-library/react";

import {
  MemoryRouter,
  Route,
  Routes,
} from "react-router-dom";

import PaymentCallbackPage from "../../pages/PaymentCallbackPage";

import api from "../../services/api";

vi.mock("../../services/api", () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
  },
}));

describe("PaymentCallbackPage", () => {
  it("renders and displays the pending payment state", async () => {
    api.post.mockResolvedValue({
      data: {
        payment_status: "PENDING",
        message: "Payment is still pending.",
      },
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

    await waitFor(() => {
      expect(
        screen.getByRole("heading", {
          name: /payment not confirmed yet/i,
        })
      ).toBeInTheDocument();
    });

    expect(api.post).toHaveBeenCalledWith(
      "/payments/verify/",
      { reference: "LL-TEST-REFERENCE" }
    );
  });

  it("does not treat an unverified reference as successful", async () => {
    api.post.mockRejectedValue(
      new Error("Invalid reference")
    );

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
      screen.queryByRole("heading", {
        name: /payment confirmed/i,
      })
    ).not.toBeInTheDocument();
  });

  it("displays success only when the backend confirms payment", async () => {
    api.post.mockResolvedValue({
      data: {
        payment_status: "PAID",
        message: "Payment verified and order confirmed.",
      },
    });

    render(
      <MemoryRouter
        initialEntries={[
          "/payment/callback?reference=LL-VALID-REFERENCE",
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
      expect(
        screen.getByRole("heading", {
          name: /payment confirmed/i,
        })
      ).toBeInTheDocument();
    });
  });
});