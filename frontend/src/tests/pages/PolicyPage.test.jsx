import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import PolicyPage from "../../pages/PolicyPage";

describe("PolicyPage", () => {
  it("renders the shipping policy", () => {
    render(
      <MemoryRouter initialEntries={["/policies/shipping"]}>
        <Routes>
          <Route
            path="/policies/:policy"
            element={<PolicyPage />}
          />
        </Routes>
      </MemoryRouter>
    );

    expect(
      screen.getByRole("heading", {
        name: /shipping policy/i,
      })
    ).toBeInTheDocument();
  });

  it("renders the returns policy", () => {
    render(
      <MemoryRouter initialEntries={["/policies/returns"]}>
        <Routes>
          <Route
            path="/policies/:policy"
            element={<PolicyPage />}
          />
        </Routes>
      </MemoryRouter>
    );

    expect(
      screen.getByRole("heading", {
        name: /returns & hygiene policy/i,
      })
    ).toBeInTheDocument();
  });
});