import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Field, PrimaryButton, TextInput } from "./ui";

describe("ui primitives", () => {
  it("Field renders its label and error message", () => {
    render(
      <Field label="Email" error="required">
        <TextInput />
      </Field>
    );
    expect(screen.getByText("Email")).toBeInTheDocument();
    expect(screen.getByText("required")).toBeInTheDocument();
  });

  it("PrimaryButton renders children and handles clicks", async () => {
    const onClick = vi.fn();
    render(<PrimaryButton onClick={onClick}>Save</PrimaryButton>);
    await userEvent.click(screen.getByRole("button", { name: "Save" }));
    expect(onClick).toHaveBeenCalledOnce();
  });
});
