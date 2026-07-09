import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Modal from "./Modal";

describe("Modal", () => {
  it("is not rendered when closed", () => {
    render(<Modal open={false} title="Hi" onClose={() => {}}>body</Modal>);
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("exposes dialog semantics and an accessible label", () => {
    render(<Modal open title="Edit goal" onClose={() => {}}>body</Modal>);
    const dialog = screen.getByRole("dialog");
    expect(dialog).toHaveAttribute("aria-modal", "true");
    expect(dialog).toHaveAttribute("aria-label", "Edit goal");
  });

  it("closes on Escape and on the close button", async () => {
    const onClose = vi.fn();
    render(<Modal open title="X" onClose={onClose}>body</Modal>);
    await userEvent.keyboard("{Escape}");
    expect(onClose).toHaveBeenCalledTimes(1);
    await userEvent.click(screen.getByRole("button", { name: /close dialog/i }));
    expect(onClose).toHaveBeenCalledTimes(2);
  });
});
