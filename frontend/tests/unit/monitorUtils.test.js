import { describe, expect, it } from "vitest";

import {
  formatEventLabel,
  formatStatusLabel,
  getStatusClasses,
} from "@/components/monitor/utils";

describe("monitor utils", () => {
  it("formats snake_case status values for display", () => {
    expect(formatStatusLabel("partial_success")).toBe("Partial Success");
    expect(formatStatusLabel("partial_failure")).toBe("Partial Failure");
    expect(formatStatusLabel("send_status")).toBe("Send Status");
  });

  it("normalizes status tone classes case-insensitively", () => {
    expect(getStatusClasses("Success")).toContain("emerald");
    expect(getStatusClasses("partial_success")).toContain("amber");
    expect(getStatusClasses("FAILED")).toContain("red");
  });

  it("formats known event labels", () => {
    expect(formatEventLabel("conversation_approved")).toBe("Workflow Approved");
  });
});