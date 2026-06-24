import { describe, expect, it } from "vitest";
import { buildWorkflowAlerts, emptyWorkflow, LANG_LABELS, LANGUAGE_OPTIONS } from "@/lib/workflow";

describe("workflow helpers", () => {
  it("creates a complete empty workflow shape", () => {
    expect(emptyWorkflow()).toMatchObject({
      subject: "",
      body: "",
      severity: "Medium",
      translations: {},
      planned_platforms: [],
      fallback_platforms: [],
      translation_status: "skipped",
      draft_status: "unknown",
      delivery_attempts: [],
    });
  });

  it("defines supported language labels", () => {
    expect(LANGUAGE_OPTIONS.map((item) => item.value)).toEqual(["vi", "cn", "ko"]);
    expect(LANG_LABELS.vi).toBe("Vietnamese");
  });

  it("builds draft/translation warning and success alerts", () => {
    expect(buildWorkflowAlerts({ draft_status: "fallback" })).toContainEqual(
      expect.objectContaining({ type: "warning" })
    );
    expect(buildWorkflowAlerts({ draft_status: "success", drafter_attempts: 2 })).toContainEqual(
      expect.objectContaining({ text: expect.stringContaining("retry") })
    );
    expect(buildWorkflowAlerts({ translation_status: "failed" })).toContainEqual(
      expect.objectContaining({ text: expect.stringContaining("Translation failed") })
    );
    expect(buildWorkflowAlerts({ draft_status: "success", translation_status: "success" })).toContainEqual(
      expect.objectContaining({ type: "success" })
    );
  });
});
