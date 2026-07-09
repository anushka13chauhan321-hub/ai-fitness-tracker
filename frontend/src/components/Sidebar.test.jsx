import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { NavList, MobileSidebar } from "./Sidebar";
import { navItems } from "../lib/navItems";

describe("Sidebar navigation", () => {
  it("renders a link for every nav item", () => {
    render(
      <MemoryRouter>
        <NavList />
      </MemoryRouter>
    );
    navItems.forEach((item) => {
      expect(screen.getByRole("link", { name: new RegExp(item.label, "i") })).toBeInTheDocument();
    });
  });

  it("calls onNavigate when a link is clicked (mobile drawer auto-close)", async () => {
    const onNavigate = vi.fn();
    render(
      <MemoryRouter>
        <NavList onNavigate={onNavigate} />
      </MemoryRouter>
    );
    await userEvent.click(screen.getByRole("link", { name: /dashboard/i }));
    expect(onNavigate).toHaveBeenCalled();
  });

  it("mobile drawer closes via its close button", async () => {
    const onClose = vi.fn();
    render(
      <MemoryRouter>
        <MobileSidebar open onClose={onClose} />
      </MemoryRouter>
    );
    await userEvent.click(screen.getByRole("button", { name: /close menu/i }));
    expect(onClose).toHaveBeenCalled();
  });
});
