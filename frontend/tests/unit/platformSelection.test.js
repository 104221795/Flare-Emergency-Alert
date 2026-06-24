import { describe, expect, it } from "vitest";

import {
  getAvailableDispatchPlatforms,
  resolveSelectedDispatchPlatforms,
} from "@/lib/platformSelection";

describe("platformSelection utilities", () => {
  it("combines planned and fallback platforms without duplicates", () => {
    const platforms = getAvailableDispatchPlatforms({
      planned_platforms: ["email", "sms"],
      fallback_platforms: ["sms", "telegram"],
    });

    expect(platforms).toEqual(["email", "sms", "telegram"]);
  });

  it("returns all available platforms for all-send mode", () => {
    expect(
      resolveSelectedDispatchPlatforms("all", ["email", "sms"])
    ).toEqual(["email", "sms"]);
  });

  it("filters array send mode to available platforms only", () => {
    expect(
      resolveSelectedDispatchPlatforms(
        ["email", "zalo", "telegram"],
        ["email", "telegram"]
      )
    ).toEqual(["email", "telegram"]);
  });

  it("returns an empty array when single send mode is unavailable", () => {
    expect(
      resolveSelectedDispatchPlatforms("sms", ["email"])
    ).toEqual([]);
  });
});