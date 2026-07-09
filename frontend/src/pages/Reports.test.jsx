import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ToastProvider } from "../context/ToastContext";
import Reports from "./Reports";
import { reportsApi } from "../api/reportsApi";

vi.mock("../api/reportsApi", () => ({
  reportsApi: { download: vi.fn(() => Promise.resolve()) },
}));

function renderReports() {
  return render(
    <ToastProvider>
      <Reports />
    </ToastProvider>
  );
}

describe("Reports page", () => {
  beforeEach(() => vi.clearAllMocks());

  it("shows the three periods and three export formats", () => {
    renderReports();
    ["Weekly", "Monthly", "Yearly"].forEach((p) =>
      expect(screen.getByText(p)).toBeInTheDocument()
    );
    ["PDF", "CSV", "Excel"].forEach((f) =>
      expect(screen.getByText(f)).toBeInTheDocument()
    );
  });

  it("downloads the selected period in the chosen format and toasts success", async () => {
    renderReports();
    // Choose the monthly period.
    await userEvent.click(screen.getByText("Monthly"));
    // Trigger a PDF download.
    await userEvent.click(screen.getByText("PDF"));

    expect(reportsApi.download).toHaveBeenCalledWith("monthly", "pdf");
    expect(await screen.findByText(/PDF report downloaded/i)).toBeInTheDocument();
  });
});
