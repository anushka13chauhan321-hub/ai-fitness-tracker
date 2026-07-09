import { useState } from "react";
import { metricsApi } from "../api/metricsApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import { Field, TextInput, Select, PrimaryButton } from "../components/ui";

const ACTIVITY = [
  { value: "sedentary", label: "Sedentary (little/no exercise)" },
  { value: "light", label: "Light (1-3 days/week)" },
  { value: "moderate", label: "Moderate (3-5 days/week)" },
  { value: "active", label: "Active (6-7 days/week)" },
  { value: "very_active", label: "Very active (physical job)" },
];

const emptyForm = {
  weight: "",
  height: "",
  age: "",
  gender: "male",
  activity_level: "moderate",
};

const categoryColor = {
  Underweight: "text-sky-600 dark:text-sky-400",
  "Normal weight": "text-emerald-600 dark:text-emerald-400",
  Overweight: "text-amber-600 dark:text-amber-400",
  Obese: "text-red-600 dark:text-red-400",
};

function ResultCard({ label, value, unit }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-900/40">
      <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-1 text-xl font-bold text-slate-800 dark:text-slate-100">
        {value}
        {unit && (
          <span className="ml-1 text-sm font-medium text-slate-400">{unit}</span>
        )}
      </p>
    </div>
  );
}

export default function BMICalculator() {
  const toast = useToast();
  const [form, setForm] = useState(emptyForm);
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  function validate() {
    const e = {};
    if (!form.weight || Number(form.weight) <= 0)
      e.weight = "Enter a valid weight.";
    if (!form.height || Number(form.height) <= 0)
      e.height = "Enter a valid height.";
    if (!form.age || Number(form.age) <= 0) e.age = "Enter a valid age.";
    setErrors(e);
    return Object.keys(e).length === 0;
  }

  async function handleSubmit(ev) {
    ev.preventDefault();
    if (!validate()) return;
    setLoading(true);
    try {
      const data = await metricsApi.calculate({
        weight: Number(form.weight),
        height: Number(form.height),
        age: Number(form.age),
        gender: form.gender,
        activity_level: form.activity_level,
      });
      setResult(data);
      toast.success("Metrics calculated.");
    } catch (err) {
      toast.error(getErrorMessage(err, "Calculation failed."));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-4xl">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
          BMI & BMR Calculator
        </h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Estimate your body status and daily targets.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-800">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Field label="Weight (kg)" error={errors.weight}>
                <TextInput
                  type="number"
                  min="0"
                  step="0.1"
                  value={form.weight}
                  error={errors.weight}
                  onChange={(e) => setForm({ ...form, weight: e.target.value })}
                  placeholder="70"
                />
              </Field>
              <Field label="Height (cm)" error={errors.height}>
                <TextInput
                  type="number"
                  min="0"
                  step="0.1"
                  value={form.height}
                  error={errors.height}
                  onChange={(e) => setForm({ ...form, height: e.target.value })}
                  placeholder="175"
                />
              </Field>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <Field label="Age" error={errors.age}>
                <TextInput
                  type="number"
                  min="1"
                  value={form.age}
                  error={errors.age}
                  onChange={(e) => setForm({ ...form, age: e.target.value })}
                  placeholder="30"
                />
              </Field>
              <Field label="Gender">
                <Select
                  value={form.gender}
                  onChange={(e) => setForm({ ...form, gender: e.target.value })}
                >
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                </Select>
              </Field>
            </div>

            <Field label="Activity level">
              <Select
                value={form.activity_level}
                onChange={(e) =>
                  setForm({ ...form, activity_level: e.target.value })
                }
              >
                {ACTIVITY.map((a) => (
                  <option key={a.value} value={a.value}>
                    {a.label}
                  </option>
                ))}
              </Select>
            </Field>

            <PrimaryButton type="submit" disabled={loading}>
              {loading ? "Calculating…" : "Calculate"}
            </PrimaryButton>
          </form>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-800">
          {!result ? (
            <div className="flex h-full items-center justify-center text-center text-sm text-slate-400">
              Enter your details and hit calculate to see your results.
            </div>
          ) : (
            <div>
              <div className="mb-4 text-center">
                <p className="text-4xl font-bold text-slate-800 dark:text-slate-100">
                  {result.bmi}
                </p>
                <p
                  className={`text-sm font-semibold ${
                    categoryColor[result.bmi_category] || "text-slate-500"
                  }`}
                >
                  {result.bmi_category}
                </p>
                <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {result.body_status}
                </p>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <ResultCard label="BMR" value={result.bmr} unit="kcal" />
                <ResultCard
                  label="Recommended"
                  value={result.recommended_calories}
                  unit="kcal/day"
                />
                <ResultCard
                  label="Water"
                  value={result.recommended_water_ml}
                  unit="ml/day"
                />
                <ResultCard
                  label="Healthy weight"
                  value={`${result.healthy_weight_min}–${result.healthy_weight_max}`}
                  unit="kg"
                />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
