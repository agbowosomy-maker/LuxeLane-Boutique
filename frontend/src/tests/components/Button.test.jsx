
import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Button from "../../components/common/Button";

describe("Button", () => {
  it("renders its label", () => {
    render(<Button>Shop now</Button>);

    expect(
      screen.getByRole("button", { name: /shop now/i })
    ).toBeInTheDocument();
  });

  it("calls onClick when clicked", async () => {
    const user = userEvent.setup();
    const handleClick = vi.fn();

    render(<Button onClick={handleClick}>Add to bag</Button>);

    await user.click(
      screen.getByRole("button", { name: /add to bag/i })
    );

    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it("can be disabled", () => {
    render(<Button disabled>Continue</Button>);

    expect(
      screen.getByRole("button", { name: /continue/i })
    ).toBeDisabled();
  });
});
