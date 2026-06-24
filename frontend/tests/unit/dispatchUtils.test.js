import { describe, expect, it } from "vitest";
import { buildDeliveryRows, buildPreviewContent, getPlatformInfo } from "@/components/dashboard/dispatch/dispatchUtils";

describe("dispatch utilities", () => {
  it("prefers full delivery attempts over only last_delivery", () => {
    const rows = buildDeliveryRows({
      last_delivery: { results: { telegram: { ok: true } } },
      delivery_attempts: [
        { results: { email: { ok: false, error: "fail" } } },
        { results: { telegram: { ok: true } } },
      ],
    });
    expect(rows).toEqual([
      { platform: "email", result: { ok: false, error: "fail" }, attempt: 1 },
      { platform: "telegram", result: { ok: true }, attempt: 2 },
    ]);
  });

  it("falls back to last_delivery when there are no attempts", () => {
    expect(buildDeliveryRows({ last_delivery: { results: { email: { ok: true } } } })).toEqual([
      { platform: "email", result: { ok: true }, attempt: 1 },
    ]);
  });

  it("builds all-language and single-language previews", () => {
    const workflow = {
      subject: "Subject",
      body: "English body",
      translations: { vi: { subject: "VI subject", body: "Vietnamese body" } },
    };
    expect(buildPreviewContent(workflow, "english")).toEqual({ subject: "Subject", body: "English body" });
    expect(buildPreviewContent(workflow, "all").body).toContain("--- VI ---");
    expect(buildPreviewContent(workflow, "vi")).toEqual({ subject: "VI subject", body: "Vietnamese body" });
  });

  it("derives platforms, flags, and preview tabs", () => {
    expect(
      getPlatformInfo({ planned_platforms: ["email"], fallback_platforms: ["telegram"] })
    ).toMatchObject({
      primaryPlatforms: ["email"],
      fallbackPlatforms: ["telegram"],
      platforms: ["email", "telegram"],
      hasEmail: true,
      hasTelegram: true,
      channelTabs: ["email", "telegram"],
    });
  });
});
