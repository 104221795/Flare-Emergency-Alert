import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { act, renderHook, waitFor } from "@testing-library/react";
import useDashboardActions from "@/hooks/useDashboardActions";
import useDashboardState from "@/hooks/useDashboardState";
import useAdminRecipients from "@/hooks/useAdminRecipients";
import { setCurrentUser } from "@/lib/auth";
import { api } from "@/lib/api";

vi.mock("@/lib/api", () => ({
  api: {
    runDraftWorkflow: vi.fn(),
    getConversation: vi.fn(),
    getAvailablePlatforms: vi.fn(),
    runTranslationWorkflow: vi.fn(),
    regenerateTranslation: vi.fn(),
    sendTestEmail: vi.fn(),
    sendTestSMS: vi.fn(),
    sendTestTelegram: vi.fn(),
    approveWorkflow: vi.fn(),
    dispatchWorkflow: vi.fn(),
    pinConversation: vi.fn(),
    unpinConversation: vi.fn(),
    highlightConversation: vi.fn(),
    unhighlightConversation: vi.fn(),
    deleteConversation: vi.fn(),
    restoreConversation: vi.fn(),
    getConversations: vi.fn(),
    getRecipients: vi.fn(),
    getAuditLogs: vi.fn(),
    getResumableWorkflows: vi.fn(),
    logout: vi.fn(),
    createRecipient: vi.fn(),
    updateRecipient: vi.fn(),
    toggleRecipient: vi.fn(),
  },
}));

function makeActions(overrides = {}) {
  const args = {
    incidentType: "Fire / Smoke Incident",
    details: "Smoke near gym",
    recipientScope: ["all"],
    recipientOptions: [{ department: "Grade1" }, { department: "Grade2" }],
    languages: ["vi", "ko"],
    workflow: {
      conversation_id: "conv-1",
      correlation_id: "corr-1",
      subject: "Subject",
      body: "Body",
      severity: "High",
      translations: { vi: { subject: "VI", body: "Body VI" } },
      planned_platforms: ["email"],
      fallback_platforms: ["telegram"],
    },
    setWorkflow: vi.fn(),
    setLoadingAction: vi.fn(),
    setError: vi.fn(),
    setNotice: vi.fn(),
    setDispatchNotice: vi.fn(),
    loadConversations: vi.fn(),
    ...overrides,
  };
  return { args, hook: renderHook(() => useDashboardActions(args)) };
}

describe("useDashboardActions", () => {
  beforeEach(() => vi.clearAllMocks());

  it("runs draft workflow and stores returned workflow", async () => {
    api.runDraftWorkflow.mockResolvedValue({ subject: "Draft", body: "Draft body", severity: "High" });
    const { args, hook } = makeActions();
    await act(async () => hook.result.current.runWorkflow({ preventDefault: vi.fn() }));
    expect(api.runDraftWorkflow).toHaveBeenCalledWith(expect.objectContaining({ incident_type: "Fire / Smoke Incident", details: "Smoke near gym", recipient_scope: "all" }));
    expect(args.setWorkflow).toHaveBeenCalledWith(expect.objectContaining({ subject: "Draft", body: "Draft body" }));
    expect(args.loadConversations).toHaveBeenCalled();
  });

  it("blocks drafting with blank details", async () => {
    const { args, hook } = makeActions({ details: "   " });
    await act(async () => hook.result.current.runWorkflow({ preventDefault: vi.fn() }));
    expect(args.setError).toHaveBeenCalledWith("Please enter incident details.");
    expect(api.runDraftWorkflow).not.toHaveBeenCalled();
  });

  it("translates only missing languages", async () => {
    api.runTranslationWorkflow.mockResolvedValue({ translations: { ko: { subject: "KO", body: "Body KO" } }, translation_status: "success" });
    const { args, hook } = makeActions();
    await act(async () => hook.result.current.proceedToTranslation());
    expect(api.runTranslationWorkflow).toHaveBeenCalledWith(expect.objectContaining({ languages: ["ko"] }));
    expect(args.setWorkflow).toHaveBeenCalledWith(expect.any(Function));
  });

  it("regenerates a single translation and reports missing response", async () => {
    api.regenerateTranslation.mockResolvedValue({ translations: { vi: { subject: "New", body: "New body" } } });
    const { args, hook } = makeActions();
    await act(async () => hook.result.current.regenerateTranslation("vi"));
    expect(api.regenerateTranslation).toHaveBeenCalledWith(expect.objectContaining({ languages: ["vi"] }));
    expect(args.setWorkflow).toHaveBeenCalledWith(expect.any(Function));
  });

  it("dry-runs only selected available channels", async () => {
    api.sendTestEmail.mockResolvedValue({ ok: true });
    api.sendTestTelegram.mockResolvedValue({ ok: true });
    const { args, hook } = makeActions();
    await act(async () => hook.result.current.runDryRunSend("email"));
    expect(api.sendTestEmail).toHaveBeenCalled();
    expect(api.sendTestTelegram).not.toHaveBeenCalled();
    expect(args.setDispatchNotice).toHaveBeenCalledWith("Dry-run test sent successfully.");

    vi.clearAllMocks();
    const { hook: hook2 } = makeActions();
    await act(async () => hook2.result.current.runDryRunSend("all"));
    expect(api.sendTestEmail).toHaveBeenCalled();
    expect(api.sendTestTelegram).toHaveBeenCalled();
  });

  it("approves send with selected platforms and stores delivery response", async () => {
    api.approveWorkflow.mockResolvedValue({ ok: true });

    api.dispatchWorkflow.mockResolvedValue({
      ok: true,
      last_delivery: { ok: true },
      delivery_attempts: [
        { results: { email: { ok: true } } },
      ],
      monitor: { status: "healthy" },
    });

    const { args, hook } = makeActions({
      recipientScope: ["department:Grade1"],
    });

    await act(async () =>
      hook.result.current.approveAndSend("telegram")
    );

    expect(api.approveWorkflow).toHaveBeenCalledWith(
      expect.objectContaining({
        conversation_id: "conv-1",
        correlation_id: "corr-1",
      })
    );

    expect(api.dispatchWorkflow).toHaveBeenCalledWith(
      expect.objectContaining({
        planned_platforms: ["telegram"],
        recipient_scope: "department:Grade1",
      })
    );

    expect(args.setDispatchNotice).toHaveBeenCalledWith(
      "Dispatch completed."
    );

    expect(args.loadConversations).toHaveBeenCalled();
  });

  it("runs history actions then reloads conversations", async () => {
    api.pinConversation.mockResolvedValue({ ok: true });
    const { args, hook } = makeActions();
    await act(async () => hook.result.current.historyAction("pin", { conversation_id: "conv-1" }));
    expect(api.pinConversation).toHaveBeenCalledWith("conv-1");
    expect(args.loadConversations).toHaveBeenCalled();
  });
});

describe("useDashboardState", () => {
  beforeEach(() => vi.clearAllMocks());

  it("redirects to intro page when no user is stored", async () => {
    renderHook(() => useDashboardState());
    await waitFor(() => expect(globalThis.__TEST_ROUTER__.replace).toHaveBeenCalledWith("/"));
  });

  it("loads user, conversations, recipients and resumable workflows", async () => {
    setCurrentUser({ username: "admin" }, true);
    api.getConversations.mockResolvedValue([{ conversation_id: "1", title: "A" }]);
    api.getRecipients.mockResolvedValue([{ id: 1, name: "Parent" }]);
    api.getResumableWorkflows.mockResolvedValue([{ conversation_id: "draft-1" }]);
    const { result } = renderHook(() => useDashboardState());
    await waitFor(() => expect(result.current.user).toEqual({ username: "admin" }));
    await waitFor(() => expect(result.current.conversations).toHaveLength(1));
    await waitFor(() => expect(result.current.recipientOptions).toHaveLength(1));
    await waitFor(() => expect(result.current.resumeQueue).toHaveLength(1));
  });
});

describe("useAdminRecipients", () => {
  beforeEach(() => vi.clearAllMocks());

  it("loads recipients/logs and supports create/update/toggle flows", async () => {
    api.getRecipients.mockResolvedValue([{ id: 1, name: "Parent" }]);
    api.getAuditLogs.mockResolvedValue([{ event_type: "created" }]);
    api.createRecipient.mockResolvedValue({ ok: true });
    api.updateRecipient.mockResolvedValue({ ok: true });
    api.toggleRecipient.mockResolvedValue({ ok: true });

    const { result } = renderHook(() => useAdminRecipients());
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.recipients).toHaveLength(1);
    expect(result.current.logs).toHaveLength(1);

    await act(async () => result.current.saveForm());
    expect(api.createRecipient).toHaveBeenCalled();

    act(() => result.current.startEdit({ id: 1, name: "Parent" }));
    await act(async () => result.current.saveForm());
    expect(api.updateRecipient).toHaveBeenCalledWith(1, expect.objectContaining({ name: "Parent" }));

    await act(async () => result.current.toggleRecipient(1));
    expect(api.toggleRecipient).toHaveBeenCalledWith(1);
  });
});
