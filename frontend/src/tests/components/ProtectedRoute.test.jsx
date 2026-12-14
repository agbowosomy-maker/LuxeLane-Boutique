import { describe, expect, it } from "vitest";
import {
  render,
  screen,
} from "@testing-library/react";

import {
  MemoryRouter,
  Route,
  Routes,
  useLocation,
} from "react-router-dom";

import { AuthContext } from "../../hooks/useAuth";
import ProtectedRoute from "../../components/ProtectedRoute";

function LocationDisplay() {
  const location = useLocation();

  return (
    <p>Current route: {location.pathname}</p>
  );
}

function renderProtected(
  authValue,
  initialEntry = "/account"
) {
  return render(
    <AuthContext.Provider value={authValue}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <Routes>
          <Route
            path="/account"
            element={
              <ProtectedRoute>
                <h1>Customer account</h1>
              </ProtectedRoute>
            }
          />

          <Route
            path="/login"
            element={<LocationDisplay />}
          />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>
  );
}

describe("ProtectedRoute", () => {
  it("shows loading while authentication is being checked", () => {
    renderProtected({
      user: null,
      loading: true,
      isAuthenticated: false,
    });

    expect(
      screen.getByRole("status")
    ).toHaveTextContent("Checking your account");
  });

  it("renders protected content for an authenticated customer", () => {
    renderProtected({
      user: {
        id: 1,
        email: "customer@example.com",
      },
      loading: false,
      isAuthenticated: true,
    });

    expect(
      screen.getByRole("heading", {
        name: "Customer account",
      })
    ).toBeInTheDocument();
  });

  it("redirects unauthenticated customers to login", () => {
    renderProtected({
      user: null,
      loading: false,
      isAuthenticated: false,
    });

    expect(
      screen.getByText("Current route: /login")
    ).toBeInTheDocument();
  });
});