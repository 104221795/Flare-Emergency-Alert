import { describe, expect, it } from "vitest";

import {
  buildWorkflowPreview,
  getWorkflowDisplayId,
  getWorkflowSortTime,
  getWorkflowTitle,
} from "@/lib/historyWorkflow";

describe("historyWorkflow utilities", () => {
  it("builds a fallback title from the workflow id", () => {
    expect(
      getWorkflowTitle({ conversation_id: "1234567890abcdef" })
    ).toBe("Incident 12345678");
  });

  it("prefers correlation id for history display ids", () => {
    expect(
      getWorkflowDisplayId({
        conversation_id: "conversation-12345678",
        correlation_id: "correlation-87654321",
      })
    ).toBe("correlat");
  });

  it("sorts workflows by updated_at before created_at", () => {
    const timestamp = getWorkflowSortTime({
      created_at: "2026-05-01T00:00:00Z",
      updated_at: "2026-05-02T00:00:00Z",
    });

    expect(timestamp).toBe(Date.parse("2026-05-02T00:00:00Z"));
  });

  it("builds preview data from draft and translation messages", () => {
    const preview = buildWorkflowPreview({
      title: "Storm Warning",
      messages: [
        {
          type: "draft",
          subject: "Weather Alert",
          body: "Dismissal is delayed.",
          severity: "High",
        },
        {
          type: "translation",
          language: "vi",
          subject: "Cảnh báo thời tiết",
          body: "Tan học bị trì hoãn.",
        },
      ],
    });

    expect(preview).toEqual({
      subject: "Weather Alert",
      body: "Dismissal is delayed.",
      severity: "High",
      translations: {
        vi: {
          subject: "Cảnh báo thời tiết",
          body: "Tan học bị trì hoãn.",
        },
      },
      planned_platforms: ["email"],
      fallback_platforms: [],
    });
  });

  it("uses sent channel records to infer planned platforms", () => {
    const preview = buildWorkflowPreview({
      messages: [
        {
          type: "sms_sent",
          body: "SMS sent",
          severity: "Medium",
        },
        {
          type: "telegram_sent",
          body: "Telegram sent",
          severity: "Medium",
        },
      ],
    });

    expect(preview.planned_platforms).toEqual(["sms", "telegram"]);
  });
});