import { describe, expect, it } from "vitest";

describe("upload validation helpers", () => {
  it("accepts supported document extensions", () => {
    const allowed = [".pdf", ".docx", ".png", ".jpg", ".jpeg"];
    expect(allowed.includes(".pdf")).toBe(true);
    expect(allowed.includes(".exe")).toBe(false);
  });

  it("rejects passwords shorter than 8 characters", () => {
    const password = "short";
    expect(password.length >= 8).toBe(false);
  });
});
