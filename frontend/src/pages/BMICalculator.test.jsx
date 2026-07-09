import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ToastProvider } from "../context/ToastContext";
import BMICalculator from "./BMICalculator";
import { metricsApi } from "../api/metricsApi";

vi.mock("../api/metricsApi", () => ({
  metricsApi: {
    calculate: vi.fn(() =>
      Promise.resolve({
        bmi: 22.9,
        bmi_category: "Normal weight",
        body_status: "Healthy range — keep it up!",
        bmr: 1649,
        recommended_calories: 2556,
        recommended_water_ml: 2450,
        healthy_weight_min: 56.6,
        healthy_weight_max: 76.2,
      })
    ),
  },
}));

function renderCalc() {
  return render(
    <ToastProvider>
      <BMICalculator />
    </ToastProvider>
  );
}

describe("BMICalculator page", () => {
  beforeEach(() => vi.clearAllMocks());

  it("shows an empty state before calculating", () => {
    renderCalc();
    expect(screen.getByText(/hit calculate to see your results/i)).toBeInTheDocument();
  });

  it("submits the form and renders the computed metrics", async () => {
    renderCalc();
    await userEvent.type(screen.getByPlaceholderText("70"), "70");
    await userEvent.type(screen.getByPlaceholderText("175"), "175");
    await userEvent.type(screen.getByPlaceholderText("30"), "30");
    await userEvent.click(screen.getByRole("button", { name: /calculate/i }));

    expect(metricsApi.calculate).toHaveBeenCalledOnce();
    expect(await screen.findByText("22.9")).toBeInTheDocument();
    expect(screen.getByText("Normal weight")).toBeInTheDocument();
    expect(screen.getByText("1649")).toBeInTheDocument();
  });
});
