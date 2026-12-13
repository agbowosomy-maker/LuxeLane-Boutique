import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import VariantSelector from "../../components/product/VariantSelector";

describe("VariantSelector", () => {
  it("renders available variant options", () => {
    const variants = [
      { id: 1, size: "Small", stock_quantity: 5 },
      { id: 2, size: "Medium", stock_quantity: 3 },
    ];

    render(
      <VariantSelector
        variants={variants}
        selections={{ size: "", color: "" }}
        selectedVariant={null}
        onSelectionChange={() => {}}
      />
    );

    expect(screen.getByText(/small/i)).toBeInTheDocument();
    expect(screen.getByText(/medium/i)).toBeInTheDocument();
  });

  it("notifies the parent when a variant is selected", async () => {
    const user = userEvent.setup();
    const onSelectionChange = vi.fn();

    const variants = [
      { id: 1, size: "Small", stock_quantity: 5 },
      { id: 2, size: "Medium", stock_quantity: 3 },
    ];

    render(
      <VariantSelector
        variants={variants}
        selections={{ size: "", color: "" }}
        selectedVariant={null}
        onSelectionChange={onSelectionChange}
      />
    );

    await user.click(screen.getByText(/medium/i));

    expect(onSelectionChange).toHaveBeenCalledWith("size", "Medium");
  });
});