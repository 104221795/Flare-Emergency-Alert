import React from "react";
import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import DeliveryResultsPanel from "@/components/dashboard/dispatch/DeliveryResultsPanel";
import DispatchActions from "@/components/dashboard/dispatch/DispatchActions";
import DispatchCountdownModal from "@/components/dashboard/dispatch/DispatchCountdownModal";
import DispatchPanel from "@/components/dashboard/dispatch/DispatchPanel";
import DispatchPreviewPanel from "@/components/dashboard/dispatch/DispatchPreviewPanel";
import DispatchSummaryCards from "@/components/dashboard/dispatch/DispatchSummaryCards";
import RecipientScopeSelector from "@/components/dashboard/dispatch/RecipientScopeSelector";
import SendChannelsPanel from "@/components/dashboard/dispatch/SendChannelsPanel";
import SeverityConfirmModal from "@/components/dashboard/dispatch/SeverityConfirmModal";

const workflow = {
  subject: "Emergency Subject",
  body: "English body",
  severity: "High",
  planned_platforms: ["email"],
  fallback_platforms: ["telegram"],
  translations: { vi: { subject: "VI", body: "Vietnamese body" } },
  delivery_attempts: [
    { results: { email: { ok: false, error: "SMTP failed", results: [{ recipient: "p@example.com", status: "failed" }] } } },
    { results: { telegram: { ok: true, results: [] } } },
  ],
  dispatch_estimate: { department_breakdown: { Grade1: 2, Grade2: 1 } },
};

describe("dispatch components", () => {
  it("DeliveryResultsPanel renders all attempts and attempt numbers", () => {
    render(<DeliveryResultsPanel deliveryRows={[{ platform: "email", attempt: 1, result: { ok: false, error: "Failed", results: [{ recipient: "a", status: "failed" }] } }, { platform: "telegram", attempt: 2, result: { ok: true, results: [] } }]} />);
    expect(screen.getByText("Delivery Results")).toBeInTheDocument();
    expect(screen.getByText("Attempt 1")).toBeInTheDocument();
    expect(screen.getByText("Attempt 2")).toBeInTheDocument();
    expect(screen.getByText("Error: Failed")).toBeInTheDocument();
  });

  it("DeliveryResultsPanel shows pending SMS as pending while callback is outstanding", () => {
    render(
      <DeliveryResultsPanel
        deliveryRows={[
          {
            platform: "sms",
            attempt: 1,
            result: {
              ok: false,
              results: [
                {
                  recipient: "0949740142",
                  status: "pending",
                  message_id: "msg-1",
                },
              ],
            },
          },
        ]}
      />
    );

    expect(screen.getByText("Pending")).toBeInTheDocument();
    expect(
      screen.getByText("Sending SMS...")
    ).toBeInTheDocument();
    expect(screen.queryByText("Failed")).not.toBeInTheDocument();
  });

  it("SendChannelsPanel renders only available dynamic platforms", async () => {
    const user = userEvent.setup();
    const setSendMode = vi.fn();
    render(<SendChannelsPanel sendMode="all" setSendMode={setSendMode} platforms={["email", "telegram"]} />);
    expect(screen.getByRole("button", { name: "All available channels" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Telegram" }));
    const updater = setSendMode.mock.calls[0][0];
    const result = updater([]);

    expect(result).toContain("telegram");
  });

  it("SendChannelsPanel handles no available channels", () => {
    render(<SendChannelsPanel sendMode="all" setSendMode={vi.fn()} platforms={[]} />);
    expect(screen.getByText(/no delivery channels/i)).toBeInTheDocument();
  });

  it("DispatchSummaryCards respects selected send mode", () => {
    const { rerender } = render(<DispatchSummaryCards workflow={workflow} translations={workflow.translations} selectedCount={3} hasEmail hasTelegram sendMode="email" />);
    expect(screen.getByText("3 Emails")).toBeInTheDocument();
    expect(screen.queryByText("Telegram Broadcast")).not.toBeInTheDocument();

    rerender(<DispatchSummaryCards workflow={workflow} translations={workflow.translations} selectedCount={3} hasEmail hasTelegram sendMode="telegram" />);
    expect(screen.queryByText("3 Emails")).not.toBeInTheDocument();
    expect(screen.getByText("Telegram Broadcast")).toBeInTheDocument();
  });

  it("DispatchActions disables all actions while loading and triggers callbacks", async () => {
    const user = userEvent.setup();
    const runDryRunSend = vi.fn();
    const setConfirmOpen = vi.fn();
    const setClearConfirmOpen = vi.fn();
    const { rerender } = render(<DispatchActions loadingAction={null} workflow={workflow} sendMode="email" runDryRunSend={runDryRunSend} setConfirmOpen={setConfirmOpen} setClearConfirmOpen={setClearConfirmOpen} />);
    await user.click(screen.getByRole("button", { name: /send test/i }));
    expect(runDryRunSend).toHaveBeenCalledWith("email");
    await user.click(screen.getByRole("button", { name: /approve & send/i }));
    expect(setConfirmOpen).toHaveBeenCalledWith(true);
    await user.click(screen.getByRole("button", { name: /clear workflow/i }));
    expect(setClearConfirmOpen).toHaveBeenCalledWith(true);

    rerender(<DispatchActions loadingAction="send" workflow={workflow} sendMode="email" runDryRunSend={runDryRunSend} setConfirmOpen={setConfirmOpen} setClearConfirmOpen={setClearConfirmOpen} />);
    expect(screen.getByRole("button", { name: /dispatching/i })).toBeDisabled();
  });

  it("DispatchPreviewPanel switches channel/language and supports expand", async () => {
    const user = userEvent.setup();
    const setChannelTab = vi.fn();
    const setLanguageTab = vi.fn();
    render(<DispatchPreviewPanel channelTabs={["email", "telegram"]} channelTab="email" setChannelTab={setChannelTab} languageTabs={["all", "english", "vi"]} languageTab="all" setLanguageTab={setLanguageTab} previewContent={{ subject: "Subject", body: "Body" }} hasEmail />);
    expect(screen.getByText("Email Preview")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Telegram" }));
    expect(setChannelTab).toHaveBeenCalledWith("telegram");
    await user.click(screen.getByRole("button", { name: "VI" }));
    expect(setLanguageTab).toHaveBeenCalledWith("vi");
  });

  it("DispatchPreviewPanel can render only English when no translations exist", () => {
    const setChannelTab = vi.fn();
    const setLanguageTab = vi.fn();

    render(
      <DispatchPreviewPanel
        channelTabs={["email"]}
        channelTab="email"
        setChannelTab={setChannelTab}
        languageTabs={["english"]}
        languageTab="english"
        setLanguageTab={setLanguageTab}
        previewContent={{
          subject: "Subject",
          body: "Body",
        }}
        hasEmail
      />
    );

    expect(screen.getByRole("button", { name: "English" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "All Languages" })).not.toBeInTheDocument();
  });

  it("RecipientScopeSelector searches and toggles departments", async () => {
    const user = userEvent.setup();
    const setRecipientScope = vi.fn();
    const setScopeSearch = vi.fn();
    render(<RecipientScopeSelector scopeSearch="" setScopeSearch={setScopeSearch} showSearch recipientOptions={[{ department: "Grade1" }, { department: "Grade2" }]} recipientScope={["all"]} setRecipientScope={setRecipientScope} filteredDepartments={[["Grade1", 1], ["Grade2", 1]]} allSelected allDepartmentValues={["department:Grade1", "department:Grade2"]} />);
    await user.type(screen.getByPlaceholderText("Search departments..."), "Grade");
    expect(setScopeSearch).toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: /Grade1/ }));
    expect(setRecipientScope).toHaveBeenCalledWith(["department:Grade1"]);
  });

  it("SeverityConfirmModal requires SEND for High/Critical and confirms lower severity", async () => {
    const user = userEvent.setup();
    const onConfirm = vi.fn();
    const setConfirmText = vi.fn();
    const { rerender } = render(<SeverityConfirmModal open severity="Critical" selectedCount={3} sendMode="all" workflow={workflow} confirmText="" setConfirmText={setConfirmText} onCancel={vi.fn()} onConfirm={onConfirm} />);
    expect(screen.getByText("Confirm Emergency Dispatch")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /confirm & send/i })).toBeDisabled();
    fireEvent.change(screen.getByPlaceholderText("Type SEND"), { target: { value: "SEND" } });
    expect(setConfirmText).toHaveBeenCalledWith("SEND");

    rerender(<SeverityConfirmModal open severity="Low" selectedCount={3} sendMode="email" workflow={workflow} confirmText="" setConfirmText={setConfirmText} onCancel={vi.fn()} onConfirm={onConfirm} />);
    await user.click(screen.getByRole("button", { name: /confirm & send/i }));
    expect(onConfirm).toHaveBeenCalled();
  });

  it("DispatchCountdownModal renders countdown and cancel", async () => {
    const user = userEvent.setup();
    const onCancel = vi.fn();
    render(<DispatchCountdownModal open secondsLeft={3} onCancel={onCancel} />);
    expect(screen.getByText("3")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /cancel/i }));
    expect(onCancel).toHaveBeenCalled();
  });

  it("DispatchPanel renders final review, results, dynamic send channels and countdown flow", async () => {
    vi.useFakeTimers();
    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    const approveAndSend = vi.fn().mockResolvedValue(undefined);
    const clearWorkflow = vi.fn();
    render(<DispatchPanel workflow={workflow} loadingAction={null} recipientScope={["all"]} setRecipientScope={vi.fn()} recipientOptions={[{ department: "Grade1" }, { department: "Grade2" }, { department: "Grade1" }]} dispatchNotice="Sent" approveAndSend={approveAndSend} runDryRunSend={vi.fn()} clearWorkflow={clearWorkflow} emptyWorkflow={() => ({})} />);
    expect(screen.getByText("Final Dispatch Review")).toBeInTheDocument();
    expect(screen.getByText(/Primary:\s*EMAIL/i)).toBeInTheDocument();
    expect(screen.getByText("Attempt 1")).toBeInTheDocument();
    expect(screen.getByText("Sent")).toBeInTheDocument();
    vi.useRealTimers();
  });
});
