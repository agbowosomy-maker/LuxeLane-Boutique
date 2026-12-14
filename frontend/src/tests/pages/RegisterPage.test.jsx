import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import RegisterPage from "../../pages/public/RegisterPage";
import api from "../../services/api";

vi.mock("../../services/api", () => ({
  default: {
    post: vi.fn(),
  },
}));

describe("RegisterPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the registration form", () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    );

    expect(
      screen.getByRole("heading", { name: /create your account/i })
    ).toBeInTheDocument();

    expect(screen.getByLabelText(/first name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/last name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/email address/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/^password$/i)).toBeInTheDocument();
  });

  it("shows a password mismatch error", async () => {
    const user = userEvent.setup();

    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    );

    await user.type(screen.getByLabelText(/first name/i), "Somy");
    await user.type(screen.getByLabelText(/last name/i), "Test");
    await user.type(screen.getByLabelText(/email address/i), "somy@example.com");
    await user.type(screen.getByLabelText(/phone number/i), "08000000000");
    await user.type(screen.getByLabelText(/^password$/i), "Password123!");
    await user.type(
      screen.getByLabelText(/confirm password/i),
      "DifferentPassword123!"
    );

    await user.click(screen.getByRole("button", { name: /create account/i }));

    expect(
      screen.getByText(/passwords do not match/i)
    ).toBeInTheDocument();

    expect(api.post).not.toHaveBeenCalled();
  });

  it("submits the existing registration API contract", async () => {
    const user = userEvent.setup();
    api.post.mockResolvedValue({ data: { id: 1 } });

    render(
      <MemoryRouter initialEntries={["/register"]}>
        <Routes>
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/login" element={<h1>Sign in</h1>} />
        </Routes>
      </MemoryRouter>
    );

    await user.type(screen.getByLabelText(/first name/i), "Somy");
    await user.type(screen.getByLabelText(/last name/i), "Test");
    await user.type(screen.getByLabelText(/email address/i), "somy@example.com");
    await user.type(screen.getByLabelText(/phone number/i), "08000000000");
    await user.type(screen.getByLabelText(/^password$/i), "Password123!");
    await user.type(
      screen.getByLabelText(/confirm password/i),
      "Password123!"
    );

    await user.click(screen.getByRole("button", { name: /create account/i }));

    await waitFor(() => {
      expect(api.post).toHaveBeenCalledWith(
        "/auth/register/",
        expect.objectContaining({
          email: "somy@example.com",
          first_name: "Somy",
          last_name: "Test",
          phone_number: "08000000000",
        })
      );
    });

    expect(
      await screen.findByRole("heading", { name: /sign in/i })
    ).toBeInTheDocument();
  });
});