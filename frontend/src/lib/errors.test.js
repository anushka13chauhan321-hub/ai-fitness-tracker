import { describe, it, expect } from "vitest";
import { getErrorMessage } from "./errors";

describe("getErrorMessage", () => {
  it("returns a string detail directly", () => {
    const err = { response: { data: { detail: "Incorrect password" } } };
    expect(getErrorMessage(err)).toBe("Incorrect password");
  });

  it("joins FastAPI validation-error arrays with field names", () => {
    const err = {
      response: {
        data: {
          detail: [
            { loc: ["body", "email"], msg: "invalid email" },
            { loc: ["body", "age"], msg: "must be positive" },
          ],
        },
      },
    };
    expect(getErrorMessage(err)).toBe(
      "email: invalid email, age: must be positive"
    );
  });

  it("falls back to err.message when there is no detail", () => {
    expect(getErrorMessage({ message: "Network Error" })).toBe("Network Error");
  });

  it("uses the provided fallback when nothing else is available", () => {
    expect(getErrorMessage({}, "Custom fallback")).toBe("Custom fallback");
  });
});
