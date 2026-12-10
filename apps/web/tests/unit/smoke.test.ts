import { describe, expect, it } from "vitest";

describe("web dashboard", () => {
  it("has valid API URL default", () => {
    const url = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    expect(url).toContain("http");
  });
});
